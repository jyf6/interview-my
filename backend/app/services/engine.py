from __future__ import annotations

import re
from typing import Any, Literal

from app.services.stages import STAGE_BY_ID, STAGE_ORDER, first_slot_id, get_slot, next_slot_id, next_stage_id
from app.services.store import Store

UserRoute = Literal[
    "normal_interview",
    "mild_emotional_guidance",
    "strong_emotional_guidance",
    "resistance_turn",
    "implicit_low_engagement",
]

StageRoute = Literal["stay", "temporary_jump", "temporary_return", "advance", "end"]


STAGE_KEYWORDS: dict[str, tuple[str, ...]] = {
    "childhood": ("小时候", "童年", "小时", "老家", "父亲", "母亲", "爸", "妈", "爷爷", "奶奶", "10岁", "十岁"),
    "education": ("学校", "读书", "老师", "同学", "大学", "中学", "青年", "考试", "专业", "毕业"),
    "career": ("工作", "上班", "单位", "同事", "领导", "职业", "创业", "项目", "生意", "岗位"),
    "family": ("结婚", "爱人", "伴侣", "孩子", "儿子", "女儿", "家庭", "成家", "照顾"),
    "later_life": ("退休", "现在", "如今", "晚年", "回头看", "感悟", "寄语", "一辈子", "人生"),
}

RESISTANCE_WORDS = ("不想说", "别提", "算了", "跳过", "没必要", "不愿提", "不多说", "过去了")
STRONG_EMOTION_WORDS = ("难受", "痛苦", "崩溃", "后悔死", "都是我的错", "受不了", "压得", "撑不住", "开心不起来")
MILD_EMOTION_WORDS = ("感慨", "怀念", "遗憾", "不容易", "有点后悔", "心酸", "难忘", "舍不得")
LOW_ENGAGEMENT_WORDS = ("嗯", "还行", "就这样", "差不多", "没什么", "记不清", "想不起来", "不知道")


class InterviewEngine:
    def __init__(self, store: Store) -> None:
        self.store = store

    def create_initial_state(self) -> dict[str, Any]:
        stage_states: dict[str, Any] = {}
        for stage_id in STAGE_ORDER:
            stage = STAGE_BY_ID[stage_id]
            first_slot = first_slot_id(stage_id)
            stage_states[stage_id] = {
                "stage_id": stage_id,
                "remaining_rounds": stage.default_rounds,
                "current_slot": first_slot,
                "slot_scores": {slot.slot_id: 0 for slot in stage.slots},
                "probe_count_by_slot": {slot.slot_id: 0 for slot in stage.slots},
                "missing_info": [],
                "status": "pending",
                "summary": "",
            }
        stage_states["opening"]["status"] = "active"
        return {
            "current_stage": "opening",
            "completed_stages": [],
            "focus_stack": [],
            "stage_states": stage_states,
            "last_route": None,
            "last_wpa": None,
        }

    def create_session(self, interviewee_id: str | None = None) -> dict[str, Any]:
        state = self.create_initial_state()
        session = self.store.create_session(interviewee_id, state)
        greeting = "采：我们不急着按时间线来，先从一个轻松点的地方开始吧，小时候家里人一般怎么称呼您？"
        self.store.add_turn(session["id"], "opening", "assistant", greeting, {"kind": "opening"})
        self.store.add_event(session["id"], "session_created", {"current_stage": "opening"})
        return session

    def handle_turn(self, session_id: str, content: str, client_action: str = "message") -> dict[str, Any]:
        session = self.store.get_session(session_id)
        state = session["state"]
        current_stage = state["current_stage"]
        user_turn = self.store.add_turn(session_id, current_stage, "user", content, {"client_action": client_action})
        self.store.add_event(session_id, "turn_received", {"turn_id": user_turn["id"], "content": content})

        analysis = self.analyze_turn(content)
        user_route = self.route_user_state(content, client_action)
        stage_route = self.route_stage(state, analysis, user_route)
        self.store.add_event(session_id, "turn_analyzed", analysis)
        self.store.add_event(session_id, "user_route_decided", {"route": user_route})
        self.store.add_event(session_id, "stage_route_decided", stage_route)

        if stage_route["route"] == "temporary_jump":
            self.apply_temporary_jump(state, stage_route)
            self.store.add_event(session_id, "temporary_jump", stage_route)
        active_stage = state["current_stage"]
        stage_state = state["stage_states"][active_stage]
        wpa = self.evaluate_wpa(content, active_stage, stage_state["current_slot"])
        self.store.add_event(session_id, "wpa_evaluated", {"stage_id": active_stage, **wpa})

        response = self.generate_response(state, content, analysis, user_route, stage_route, wpa)
        self.update_state_after_turn(state, content, user_route, stage_route, wpa)

        final_route = self.maybe_return_or_advance(state, user_route, wpa)
        if final_route["route"] != "stay":
            self.store.add_event(session_id, final_route["route"], final_route)
            response = self.generate_transition_response(state, final_route, response)

        assistant_turn = self.store.add_turn(
            session_id,
            state["current_stage"],
            "assistant",
            response,
            {
                "analysis": analysis,
                "user_route": user_route,
                "stage_route": final_route if final_route["route"] != "stay" else stage_route,
                "wpa": wpa,
            },
        )
        self.extract_fact_card(session_id, active_stage, user_turn["id"], content, analysis)
        state["last_route"] = {
            "user_route": user_route,
            "stage_route": final_route if final_route["route"] != "stay" else stage_route,
        }
        state["last_wpa"] = wpa
        status = "completed" if state["current_stage"] == "closing" and "closing" in state["completed_stages"] else "active"
        self.store.update_session_state(session_id, state, status=status)
        self.store.add_event(
            session_id,
            "reply_generated",
            {"turn_id": assistant_turn["id"], "reply": response, "current_stage": state["current_stage"]},
        )

        return {
            "turn_id": assistant_turn["id"],
            "assistant_reply": response,
            "current_stage": state["current_stage"],
            "stage_label": STAGE_BY_ID[state["current_stage"]].label,
            "stage_progress": self.get_stage_progress(state),
            "state": state,
        }

    def analyze_turn(self, text: str) -> dict[str, Any]:
        possible_stage = None
        best_score = 0
        for stage_id, keywords in STAGE_KEYWORDS.items():
            score = sum(1 for word in keywords if word in text)
            if score > best_score:
                possible_stage = stage_id
                best_score = score
        has_time = bool(re.search(r"\d{2,4}年|\d+岁|那年|小时候|后来|当时", text))
        has_place = any(word in text for word in ("家", "学校", "单位", "老家", "城市", "村", "厂", "公司"))
        has_person = any(word in text for word in ("父亲", "母亲", "爸", "妈", "老师", "同学", "同事", "领导", "孩子", "爱人"))
        has_event = any(word in text for word in ("有一次", "发生", "决定", "选择", "记得", "影响", "改变", "遇到"))
        specificity = min(1.0, (len(text) / 80) + 0.12 * sum([has_time, has_place, has_person, has_event]))
        biographical_value = min(1.0, specificity + (0.2 if has_person else 0) + (0.2 if has_event else 0))
        return {
            "possible_stage": possible_stage,
            "stage_keyword_score": best_score,
            "has_cross_stage_signal": possible_stage is not None,
            "has_time": has_time,
            "has_place": has_place,
            "has_person": has_person,
            "has_event": has_event,
            "specificity": round(specificity, 2),
            "biographical_value": round(biographical_value, 2),
        }

    def route_user_state(self, text: str, client_action: str) -> UserRoute:
        stripped = text.strip()
        if client_action == "skip_topic" or any(word in text for word in RESISTANCE_WORDS):
            return "resistance_turn"
        if any(word in text for word in STRONG_EMOTION_WORDS):
            return "strong_emotional_guidance"
        if any(word in text for word in MILD_EMOTION_WORDS):
            return "mild_emotional_guidance"
        if stripped in LOW_ENGAGEMENT_WORDS or len(stripped) <= 4 and any(word in stripped for word in LOW_ENGAGEMENT_WORDS):
            return "implicit_low_engagement"
        return "normal_interview"

    def route_stage(self, state: dict[str, Any], analysis: dict[str, Any], user_route: UserRoute) -> dict[str, Any]:
        if user_route in ("resistance_turn", "strong_emotional_guidance", "implicit_low_engagement"):
            return {"route": "stay", "reason": "用户状态优先，暂不跨阶段"}
        current_stage = state["current_stage"]
        target_stage = analysis["possible_stage"]
        if (
            target_stage
            and target_stage != current_stage
            and current_stage not in ("opening", "closing")
            and analysis["biographical_value"] >= 0.7
        ):
            return {
                "route": "temporary_jump",
                "from_stage": current_stage,
                "target_stage": target_stage,
                "reason": "用户主动提到其他阶段的高价值记忆",
            }
        return {"route": "stay", "reason": "继续当前阶段"}

    def apply_temporary_jump(self, state: dict[str, Any], stage_route: dict[str, Any]) -> None:
        current_stage = state["current_stage"]
        current_slot = state["stage_states"][current_stage]["current_slot"]
        stack_item = {
            "from_stage": current_stage,
            "from_slot": current_slot,
            "target_stage": stage_route["target_stage"],
            "reason": stage_route["reason"],
            "temporary_probe_budget": 2,
        }
        state["focus_stack"].append(stack_item)
        state["current_stage"] = stage_route["target_stage"]
        state["stage_states"][stage_route["target_stage"]]["status"] = "active"

    def evaluate_wpa(self, text: str, stage_id: str, slot_id: str) -> dict[str, Any]:
        slot = get_slot(stage_id, slot_id)
        keyword_hits = [word for word in slot.keywords if word in text]
        score = 0.1
        score += min(0.35, len(text) / 120)
        score += min(0.25, len(keyword_hits) * 0.1)
        score += 0.1 if re.search(r"\d{2,4}年|\d+岁|那年|当时|后来", text) else 0
        score += 0.1 if any(word in text for word in ("父亲", "母亲", "老师", "同学", "同事", "孩子", "爱人")) else 0
        score += 0.1 if any(word in text for word in ("有一次", "记得", "发生", "决定", "影响", "改变")) else 0
        score = min(1.0, score)
        if score >= 0.75:
            band = "high"
        elif score >= 0.45:
            band = "medium"
        else:
            band = "low"
        return {
            "stage_id": stage_id,
            "slot_id": slot_id,
            "score": round(score, 2),
            "band": band,
            "keyword_hits": keyword_hits,
        }

    def update_state_after_turn(
        self,
        state: dict[str, Any],
        text: str,
        user_route: UserRoute,
        stage_route: dict[str, Any],
        wpa: dict[str, Any],
    ) -> None:
        stage_id = state["current_stage"]
        stage_state = state["stage_states"][stage_id]
        slot_id = stage_state["current_slot"]
        stage_state["remaining_rounds"] = max(0, stage_state["remaining_rounds"] - 1)
        if user_route == "resistance_turn":
            stage_state["missing_info"].append(f"用户跳过：{get_slot(stage_id, slot_id).label}")
            next_slot = next_slot_id(stage_id, slot_id)
            if next_slot:
                stage_state["current_slot"] = next_slot
            return

        stage_state["slot_scores"][slot_id] = max(stage_state["slot_scores"][slot_id], wpa["score"])
        stage_state["probe_count_by_slot"][slot_id] += 1
        slot = get_slot(stage_id, slot_id)
        if wpa["score"] >= 0.75 or stage_state["probe_count_by_slot"][slot_id] >= slot.max_probe_count:
            if wpa["score"] < 0.45:
                stage_state["missing_info"].append(slot.label)
            next_slot = next_slot_id(stage_id, slot_id)
            if next_slot:
                stage_state["current_slot"] = next_slot

        if state["focus_stack"]:
            state["focus_stack"][-1]["temporary_probe_budget"] -= 1

    def maybe_return_or_advance(self, state: dict[str, Any], user_route: UserRoute, wpa: dict[str, Any]) -> dict[str, Any]:
        if state["focus_stack"]:
            top = state["focus_stack"][-1]
            if top["temporary_probe_budget"] <= 0 or wpa["score"] >= 0.75:
                previous = state["focus_stack"].pop()
                state["current_stage"] = previous["from_stage"]
                state["stage_states"][previous["from_stage"]]["current_slot"] = previous["from_slot"]
                return {"route": "temporary_return", "reason": "临时追问完成，回到原阶段", **previous}

        stage_id = state["current_stage"]
        stage_state = state["stage_states"][stage_id]
        all_slots_done = all(score >= 0.45 for score in stage_state["slot_scores"].values())
        if (stage_state["remaining_rounds"] <= 0 or all_slots_done) and user_route != "strong_emotional_guidance":
            if stage_id not in state["completed_stages"]:
                state["completed_stages"].append(stage_id)
            stage_state["status"] = "completed"
            if stage_id == "closing":
                return {"route": "end", "reason": "采访完成"}
            next_id = next_stage_id(stage_id)
            state["current_stage"] = next_id
            state["stage_states"][next_id]["status"] = "active"
            return {"route": "advance", "from_stage": stage_id, "target_stage": next_id, "reason": "当前阶段完成"}
        return {"route": "stay", "reason": "继续当前阶段"}

    def generate_response(
        self,
        state: dict[str, Any],
        user_text: str,
        analysis: dict[str, Any],
        user_route: UserRoute,
        stage_route: dict[str, Any],
        wpa: dict[str, Any],
    ) -> str:
        stage_id = state["current_stage"]
        slot = get_slot(stage_id, state["stage_states"][stage_id]["current_slot"])
        if user_route == "resistance_turn":
            return "采：好的，这段我们就不展开了。那换个轻松些的方向，说说这一阶段里有没有让您觉得踏实的人或事？"
        if user_route == "strong_emotional_guidance":
            return "采：从您的文字里能感受到这段经历挺沉重的，我们先不往痛处深挖了。换个轻松些的角度，那些年有没有什么人给过您一点支持？"
        if user_route == "implicit_low_engagement":
            return "采：没关系，记不清的地方咱们就不勉强回想了。换个容易一点的角度，这一阶段里您最先想到的一个人是谁？"
        if stage_route["route"] == "temporary_jump":
            return "采：这个细节听起来很关键，可能能解释您后来很多选择。我想多问一句，当时那个场景里，最让您记住的是什么？"
        if user_route == "mild_emotional_guidance":
            return f"采：这段确实会让人有些感慨。关于“{slot.label}”，现在回想起来，最清楚的一个小片段是什么？"
        if wpa["band"] == "low":
            return f"采：我们先不把问题问大，就从一个具体画面开始吧。说到“{slot.label}”，您脑子里最先浮现的是哪个场景？"
        if wpa["band"] == "medium":
            return f"采：这里已经有些画面了，我想再贴近一点。关于“{slot.label}”，当时有没有一个人、一句话或一个细节让您印象特别深？"
        return self.next_slot_prompt(state)

    def generate_transition_response(self, state: dict[str, Any], route: dict[str, Any], fallback: str) -> str:
        if route["route"] == "temporary_return":
            stage = STAGE_BY_ID[state["current_stage"]]
            slot = get_slot(state["current_stage"], state["stage_states"][state["current_stage"]]["current_slot"])
            return f"采：这段就很能解释前后的联系了。我们再回到「{stage.label}」，关于“{slot.label}”，当时真正让您记住的是什么？"
        if route["route"] == "advance":
            stage = STAGE_BY_ID[route["target_stage"]]
            return f"采：这一段我先帮您记下来了。接下来我们自然往后走一点，聊聊「{stage.label}」吧，您最先想到的是什么？"
        if route["route"] == "end":
            return "采：今天这些内容已经很完整了，我先帮您收住。最后如果只留一句话给后来的人，您最想留下什么？"
        return fallback

    def next_slot_prompt(self, state: dict[str, Any]) -> str:
        stage_id = state["current_stage"]
        slot = get_slot(stage_id, state["stage_states"][stage_id]["current_slot"])
        return f"采：这部分我大概明白了。我们接着聊“{slot.label}”，这一块您最想先从哪件小事说起？"

    def extract_fact_card(
        self,
        session_id: str,
        stage_id: str,
        turn_id: str,
        content: str,
        analysis: dict[str, Any],
    ) -> None:
        if len(content.strip()) < 12:
            return
        confidence = min(0.95, 0.45 + analysis["specificity"] * 0.4 + analysis["biographical_value"] * 0.2)
        self.store.add_fact_card(
            session_id,
            stage_id,
            "life_fragment",
            content,
            round(confidence, 2),
            [turn_id],
            {
                "has_time": analysis["has_time"],
                "has_place": analysis["has_place"],
                "has_person": analysis["has_person"],
                "has_event": analysis["has_event"],
            },
        )
        self.store.add_event(session_id, "fact_extracted", {"stage_id": stage_id, "source_turn_id": turn_id})

    def get_stage_progress(self, state: dict[str, Any]) -> dict[str, Any]:
        return {
            "completed_stages": state["completed_stages"],
            "current_stage": state["current_stage"],
            "total_stages": len(STAGE_ORDER),
            "stages": [
                {
                    "stage_id": stage_id,
                    "label": STAGE_BY_ID[stage_id].label,
                    "status": state["stage_states"][stage_id]["status"],
                }
                for stage_id in STAGE_ORDER
            ],
        }
