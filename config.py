import pygame

# 窗口配置
WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 800
FPS = 60
WINDOW_TITLE = "Signal Kitchen"

# 颜色定义
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (128, 128, 128)
LIGHT_GRAY = (200, 200, 200)
DARK_GRAY = (64, 64, 64)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)
PURPLE = (128, 0, 128)
CYAN = (0, 255, 255)
PINK = (255, 192, 203)

# 游戏常量
INITIAL_LIVES = 3
MAX_ORDERS = 3
ORDER_DURATION = 15.0  # 每个订单的持续时间（秒）
RULE_CHANGE_NOTICE_DURATION = 2.0  # 规则变化提示持续时间（秒）
SCORE_PER_ORDER = 100
COMBO_BONUS_MULTIPLIER = 0.5  # 连击加成乘数
MAX_COMBO = 10

# 真假规则提示相关
FALSE_RULE_CHANCE = 0.5  # 50%概率显示错误规则
RULE_HINT_DURATION = 5.0  # 规则提示显示持续时间

# 连击系统升级
COMBO_BREAK_DURATION = 5.0  # 连击中断时间（多少秒没操作中断）
COMBO_MULTIPLIER_BASE = 0.1  # 连击倍率基础值
MAX_COMBO_MULTIPLIER = 2.0  # 最大连击倍率

# 新订单类型配置
ORDER_TYPES = ["normal", "reverse", "repeat", "branch"]  # 订单类型
INITIAL_SPECIAL_ORDER_CHANCE = 0.1  # 初始特殊订单概率
MAX_SPECIAL_ORDER_CHANCE = 0.4  # 最大特殊订单概率

# 难度动态提升参数
BASE_ORDER_INTERVAL = 8.0  # 基础订单生成间隔
MIN_ORDER_INTERVAL = 3.0  # 最小订单生成间隔
BASE_RULE_CHANGE_INTERVAL = 30.0  # 基础规则变化间隔
MIN_RULE_CHANGE_INTERVAL = 10.0  # 最小规则变化间隔
INTERFERENCE_BASE_INTERVAL = 20.0  # 基础干扰间隔
MIN_INTERFERENCE_INTERVAL = 5.0  # 最小干扰间隔

# UI效果相关
INPUT_FEEDBACK_DURATION = 0.3  # 输入反馈持续时间
COMBO_MULTIPLIER_ANIM_DURATION = 0.5  # 连击倍率动画持续时间
SHAKE_AMPLITUDE = 5  # 错误时震动幅度

# 符号和按键定义
SYMBOLS = ["切", "翻", "加热", "装盘"]
KEYS = [pygame.K_a, pygame.K_d, pygame.K_w, pygame.K_s]
KEY_NAMES = {
    pygame.K_a: "A",
    pygame.K_d: "D",
    pygame.K_w: "W",
    pygame.K_s: "S"
}

# UI区域配置
LEFT_PANEL_WIDTH = 250
RIGHT_PANEL_WIDTH = 250
CENTER_PANEL_WIDTH = WINDOW_WIDTH - LEFT_PANEL_WIDTH - RIGHT_PANEL_WIDTH
BOTTOM_PANEL_HEIGHT = 150

# 字体配置
FONT_SIZE_SMALL = 20
FONT_SIZE_MEDIUM = 28
FONT_SIZE_LARGE = 36
FONT_SIZE_XLARGE = 48

# 订单生成配置
MIN_ORDER_LENGTH = 2
MAX_ORDER_LENGTH = 4
