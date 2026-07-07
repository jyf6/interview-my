from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class SlotConfig:
    slot_id: str
    label: str
    weight: int
    max_probe_count: int
    keywords: tuple[str, ...]


@dataclass(frozen=True)
class StageConfig:
    stage_id: str
    label: str
    default_rounds: int
    description: str
    slots: tuple[SlotConfig, ...]


STAGES: tuple[StageConfig, ...] = (
    StageConfig(
        stage_id="opening",
        label="开场/建立信任",
        default_rounds=2,
        description="用轻松的问题建立信任，降低采访压力。",
        slots=(
            SlotConfig("nickname", "称呼与开场", 2, 1, ("称呼", "名字", "小时候", "家里人")),
            SlotConfig("starting_point", "轻松入口", 2, 1, ("家", "小时候", "生活", "印象")),
        ),
    ),
    StageConfig(
        stage_id="childhood",
        label="童年往事",
        default_rounds=6,
        description="采集家庭环境、重要人物、难忘场景和早年影响。",
        slots=(
            SlotConfig("family_environment", "家庭环境", 3, 2, ("家", "父亲", "母亲", "兄弟", "姐妹", "老家")),
            SlotConfig("important_person", "重要人物", 3, 2, ("父亲", "母亲", "老师", "长辈", "朋友")),
            SlotConfig("memorable_scene", "难忘场景", 2, 2, ("记得", "有一次", "那天", "屋子", "饭桌", "味道")),
        ),
    ),
    StageConfig(
        stage_id="education",
        label="求学与青年",
        default_rounds=6,
        description="采集学校经历、青年选择、师友影响和成长变化。",
        slots=(
            SlotConfig("school_life", "学校生活", 3, 2, ("学校", "读书", "老师", "同学", "考试")),
            SlotConfig("youth_choice", "青年选择", 3, 2, ("选择", "决定", "离开", "报考", "专业")),
            SlotConfig("growth_change", "成长变化", 2, 2, ("改变", "明白", "成长", "影响", "后来")),
        ),
    ),
    StageConfig(
        stage_id="career",
        label="职业生涯",
        default_rounds=7,
        description="采集第一份工作、关键转折、职业成就和困难。",
        slots=(
            SlotConfig("first_job", "第一份工作", 3, 2, ("工作", "上班", "单位", "同事", "领导")),
            SlotConfig("turning_point", "关键转折", 3, 2, ("转折", "决定", "机会", "困难", "选择")),
            SlotConfig("achievement", "职业成就", 2, 2, ("成绩", "项目", "成功", "认可", "负责")),
        ),
    ),
    StageConfig(
        stage_id="family",
        label="家庭与情感",
        default_rounds=6,
        description="采集婚恋、家庭关系、亲情陪伴和家庭责任。",
        slots=(
            SlotConfig("partner", "伴侣关系", 3, 2, ("结婚", "爱人", "伴侣", "相识", "照顾")),
            SlotConfig("children", "子女与家庭", 3, 2, ("孩子", "儿子", "女儿", "家庭", "教育")),
            SlotConfig("family_moment", "家庭片段", 2, 2, ("团圆", "饭桌", "春节", "家里", "陪伴")),
        ),
    ),
    StageConfig(
        stage_id="later_life",
        label="晚年感悟/寄语",
        default_rounds=5,
        description="采集当下生活、回望人生、价值观和寄语。",
        slots=(
            SlotConfig("current_life", "当下生活", 2, 2, ("现在", "退休", "平时", "生活", "每天")),
            SlotConfig("reflection", "人生回望", 3, 2, ("回头看", "感悟", "遗憾", "值得", "一辈子")),
            SlotConfig("message", "寄语", 2, 2, ("希望", "年轻人", "孩子", "留下", "想说")),
        ),
    ),
    StageConfig(
        stage_id="closing",
        label="收尾",
        default_rounds=2,
        description="帮助受访者自然结束采访，补充最后想说的话。",
        slots=(
            SlotConfig("final_words", "最后补充", 2, 1, ("最后", "补充", "想说", "谢谢")),
        ),
    ),
)

STAGE_BY_ID = {stage.stage_id: stage for stage in STAGES}
STAGE_ORDER = [stage.stage_id for stage in STAGES]


def next_stage_id(stage_id: str) -> str:
    index = STAGE_ORDER.index(stage_id)
    if index >= len(STAGE_ORDER) - 1:
        return "closing"
    return STAGE_ORDER[index + 1]


def first_slot_id(stage_id: str) -> str:
    return STAGE_BY_ID[stage_id].slots[0].slot_id


def get_slot(stage_id: str, slot_id: str) -> SlotConfig:
    stage = STAGE_BY_ID[stage_id]
    return next(slot for slot in stage.slots if slot.slot_id == slot_id)


def next_slot_id(stage_id: str, slot_id: str) -> str | None:
    slots = STAGE_BY_ID[stage_id].slots
    index = next(i for i, slot in enumerate(slots) if slot.slot_id == slot_id)
    if index >= len(slots) - 1:
        return None
    return slots[index + 1].slot_id
