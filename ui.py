import pygame
import time
import math
from config import (
    WINDOW_WIDTH, WINDOW_HEIGHT,
    LEFT_PANEL_WIDTH, RIGHT_PANEL_WIDTH, CENTER_PANEL_WIDTH, BOTTOM_PANEL_HEIGHT,
    FONT_SIZE_SMALL, FONT_SIZE_MEDIUM, FONT_SIZE_LARGE, FONT_SIZE_XLARGE,
    WHITE, BLACK, GRAY, LIGHT_GRAY, DARK_GRAY,
    RED, GREEN, BLUE, YELLOW, ORANGE, PURPLE, CYAN, PINK,
    KEY_NAMES, SYMBOLS, MAX_ORDERS, INITIAL_LIVES, RULE_CHANGE_NOTICE_DURATION,
    INPUT_FEEDBACK_DURATION, COMBO_MULTIPLIER_ANIM_DURATION, SHAKE_AMPLITUDE
)
from game import GameState
from order import OrderType


class UIRenderer:
    """UI渲染器"""
    
    def __init__(self, window):
        self._window = window
        
        # 初始化字体
        pygame.font.init()
        self._font_small = pygame.font.SysFont("simhei", FONT_SIZE_SMALL)
        self._font_medium = pygame.font.SysFont("simhei", FONT_SIZE_MEDIUM)
        self._font_large = pygame.font.SysFont("simhei", FONT_SIZE_LARGE)
        self._font_xlarge = pygame.font.SysFont("simhei", FONT_SIZE_XLARGE)
        
        # 颜色方案
        self._symbol_colors = {
            "切": RED,
            "翻": BLUE,
            "加热": ORANGE,
            "装盘": GREEN
        }
        
        # 订单类型颜色
        self._order_type_colors = {
            "normal": WHITE,
            "reverse": PURPLE,
            "repeat": CYAN,
            "branch": PINK
        }
        
        # 动画效果时间
        self._effect_duration = 1.0
        
        # 屏幕震动偏移
        self._shake_offset = (0, 0)
        self._shake_time = 0
    
    def _draw_text(self, text, x, y, font, color=WHITE, center=False):
        """绘制文本
        
        Args:
            text: 文本内容
            x, y: 位置
            font: 字体
            color: 颜色
            center: 是否居中（x,y为中心点）
        """
        text_surface = font.render(str(text), True, color)
        text_rect = text_surface.get_rect()
        
        if center:
            text_rect.center = (x, y)
        else:
            text_rect.topleft = (x, y)
        
        self._window.blit(text_surface, text_rect)
        return text_rect
    
    def _draw_panel_background(self, x, y, width, height, color=DARK_GRAY, border=True):
        """绘制面板背景
        
        Args:
            x, y, width, height: 位置和尺寸
            color: 背景颜色
            border: 是否绘制边框
        """
        pygame.draw.rect(self._window, color, (x, y, width, height))
        if border:
            pygame.draw.rect(self._window, GRAY, (x, y, width, height), 2)
    
    def _update_shake(self, game):
        """更新屏幕震动效果"""
        current_time = time.time()
        wrong_input_time = game.get_last_wrong_input_time()
        
        if current_time - wrong_input_time < INPUT_FEEDBACK_DURATION:
            # 计算震动偏移
            elapsed = current_time - wrong_input_time
            progress = elapsed / INPUT_FEEDBACK_DURATION
            amplitude = SHAKE_AMPLITUDE * (1 - progress)
            
            # 随机震动
            self._shake_offset = (
                int(amplitude * (2 * (time.time() % 1) - 1)),
                int(amplitude * (2 * ((time.time() + 0.5) % 1) - 1))
            )
        else:
            self._shake_offset = (0, 0)
    
    def render(self, game):
        """渲染游戏界面
        
        Args:
            game: Game对象
        """
        # 更新震动效果
        self._update_shake(game)
        
        # 应用震动偏移
        if self._shake_offset != (0, 0):
            self._window.fill(BLACK)
            temp_surface = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
            temp_surface.fill(BLACK)
            original_window = self._window
            self._window = temp_surface
            
            # 渲染到临时表面
            self._render_internal(game)
            
            # 将临时表面绘制到主窗口（带震动偏移）
            original_window.blit(temp_surface, self._shake_offset)
            self._window = original_window
        else:
            # 填充背景
            self._window.fill(BLACK)
            self._render_internal(game)
    
    def _render_internal(self, game):
        """内部渲染方法"""
        state = game.get_state()
        
        if state == GameState.MENU:
            self._render_menu(game)
        elif state == GameState.PLAYING:
            self._render_playing(game)
        elif state == GameState.PAUSED:
            self._render_playing(game)
            self._render_pause_overlay()
        elif state == GameState.GAME_OVER:
            self._render_game_over(game)
    
    def _render_menu(self, game):
        """渲染菜单界面"""
        # 标题
        self._draw_text(
            "Signal Kitchen",
            WINDOW_WIDTH // 2, WINDOW_HEIGHT // 4,
            self._font_xlarge, CYAN, center=True
        )
        
        # 说明
        instructions = [
            "按 空格键 开始游戏",
            "",
            "操作说明：",
            "根据订单符号序列，按对应按键完成订单",
            "切 → A键 | 翻 → D键 | 加热 → W键 | 装盘 → S键",
            "",
            "新机制：",
            "• 规则变化时提示可能是假的（50%概率）",
            "• 特殊订单：反转、重复、分支",
            "• 连击倍率、输入反馈效果"
        ]
        
        y = WINDOW_HEIGHT // 2 - 80
        for line in instructions:
            self._draw_text(
                line, WINDOW_WIDTH // 2, y,
                self._font_medium, WHITE, center=True
            )
            y += FONT_SIZE_MEDIUM + 5
    
    def _render_playing(self, game):
        """渲染游戏界面"""
        # 1. 绘制各区域背景
        # 顶部状态栏
        self._draw_panel_background(0, 0, WINDOW_WIDTH, 80, DARK_GRAY, border=False)
        pygame.draw.line(self._window, GRAY, (0, 80), (WINDOW_WIDTH, 80), 2)
        
        # 左侧订单面板
        self._draw_panel_background(0, 80, LEFT_PANEL_WIDTH, WINDOW_HEIGHT - 80 - BOTTOM_PANEL_HEIGHT)
        
        # 中间主面板
        self._draw_panel_background(
            LEFT_PANEL_WIDTH, 80, CENTER_PANEL_WIDTH, 
            WINDOW_HEIGHT - 80 - BOTTOM_PANEL_HEIGHT,
            color=BLACK, border=False
        )
        
        # 右侧规则面板
        self._draw_panel_background(
            WINDOW_WIDTH - RIGHT_PANEL_WIDTH, 80, 
            RIGHT_PANEL_WIDTH, WINDOW_HEIGHT - 80 - BOTTOM_PANEL_HEIGHT
        )
        
        # 底部输入面板
        self._draw_panel_background(
            0, WINDOW_HEIGHT - BOTTOM_PANEL_HEIGHT, 
            WINDOW_WIDTH, BOTTOM_PANEL_HEIGHT
        )
        
        # 2. 渲染顶部状态栏
        self._render_top_bar(game)
        
        # 3. 渲染左侧订单列表
        self._render_order_list(game)
        
        # 4. 渲染中间激活订单
        self._render_active_order(game)
        
        # 5. 渲染右侧规则表
        self._render_rule_table(game)
        
        # 6. 渲染底部输入序列
        self._render_input_sequence(game)
        
        # 7. 渲染规则变化提示
        self._render_rule_change_notice(game)
        
        # 8. 渲染订单完成/超时效果
        self._render_order_effects(game)
        
        # 9. 渲染干扰状态图标（右上角）
        self._render_interference_icon(game)
        
        # 10. 渲染输入反馈效果
        self._render_input_feedback(game)
    
    def _render_top_bar(self, game):
        """渲染顶部状态栏"""
        # 分数
        self._draw_text(
            f"分数: {game.get_score()}",
            20, 25, self._font_large, YELLOW
        )
        
        # 生命值
        lives = game.get_lives()
        lives_text = "生命: " + "♥" * lives + "♡" * (INITIAL_LIVES - lives)
        self._draw_text(
            lives_text,
            20, 50, self._font_medium, RED
        )
        
        # 连击和倍率
        combo = game.get_combo()
        combo_multiplier = game.get_combo_multiplier()
        
        if combo > 0:
            # 计算动画缩放
            current_time = time.time()
            is_just_increased = game.is_combo_just_increased()
            increase_time = game.get_combo_increase_time()
            
            scale = 1.0
            if is_just_increased:
                elapsed = current_time - increase_time
                # 脉冲动画：快速放大然后缩小
                if elapsed < COMBO_MULTIPLIER_ANIM_DURATION:
                    progress = elapsed / COMBO_MULTIPLIER_ANIM_DURATION
                    scale = 1.0 + 0.3 * math.sin(progress * math.pi)
            
            # 绘制连击（带动态放大效果）
            combo_text = f"连击: x{combo}"
            multiplier_text = f"倍率: x{combo_multiplier:.1f}"
            
            # 基础位置
            combo_x = WINDOW_WIDTH // 2 - 80
            multiplier_x = WINDOW_WIDTH // 2 + 80
            
            # 绘制连击
            if scale > 1.0:
                # 放大时的效果：更大的字体和橙色
                scaled_size = int(FONT_SIZE_LARGE * scale)
                temp_font = pygame.font.SysFont("simhei", scaled_size)
                self._draw_text(
                    combo_text, combo_x, 30, temp_font, ORANGE
                )
                self._draw_text(
                    multiplier_text, multiplier_x, 30, temp_font, CYAN
                )
            else:
                self._draw_text(
                    combo_text, combo_x, 30, self._font_large, ORANGE
                )
                self._draw_text(
                    multiplier_text, multiplier_x, 30, self._font_large, CYAN
                )
        
        # 游戏时间
        elapsed = int(game.get_elapsed_time())
        minutes = elapsed // 60
        seconds = elapsed % 60
        self._draw_text(
            f"时间: {minutes:02d}:{seconds:02d}",
            WINDOW_WIDTH - 180, 25, self._font_medium, WHITE
        )
        
        # 下次规则变化时间
        rule_manager = game.get_rule_manager()
        time_until_change = int(rule_manager.get_time_until_next_change())
        if time_until_change <= 10:
            color = RED
        else:
            color = GRAY
        self._draw_text(
            f"规则变化: {time_until_change}秒",
            WINDOW_WIDTH - 180, 55, self._font_small, color
        )
    
    def _render_interference_icon(self, game):
        """渲染干扰状态图标（右上角）"""
        rule_manager = game.get_rule_manager()
        
        # 图标位置：右上角
        icon_x = WINDOW_WIDTH - 60
        icon_y = 15
        
        # 检查是否显示假规则
        is_false_hint = rule_manager.is_false_hint_active()
        
        # 检查是否有干扰
        is_interference = rule_manager.is_interference_active()
        
        current_time = time.time()
        
        if is_false_hint:
            # 显示警告图标（闪烁效果）
            blink = int(current_time * 4) % 2 == 0
            if blink:
                # 绘制警告三角形
                pygame.draw.polygon(
                    self._window, RED,
                    [(icon_x, icon_y), (icon_x + 20, icon_y + 30), (icon_x - 20, icon_y + 30)]
                )
                pygame.draw.polygon(
                    self._window, YELLOW,
                    [(icon_x, icon_y + 5), (icon_x + 15, icon_y + 28), (icon_x - 15, icon_y + 28)]
                )
                # 感叹号
                self._draw_text("!", icon_x, icon_y + 8, self._font_medium, RED, center=True)
                
                # 提示文字
                self._draw_text(
                    "规则可能是假的！",
                    WINDOW_WIDTH - 180, 5,
                    self._font_small, RED
                )
        
        if is_interference:
            # 显示干扰图标
            interference_map = rule_manager.get_interference_mapping()
            if interference_map:
                # 绘制干扰符号（闪烁）
                blink = int(current_time * 6) % 2 == 0
                if blink:
                    pygame.draw.circle(self._window, PURPLE, (icon_x, icon_y + 50), 15)
                    self._draw_text("?", icon_x, icon_y + 42, self._font_medium, WHITE, center=True)
    
    def _render_order_list(self, game):
        """渲染左侧订单列表"""
        order_manager = game.get_order_manager()
        active_orders = order_manager.get_active_orders()
        
        # 标题
        self._draw_text(
            "订单列表",
            10, 95, self._font_medium, WHITE
        )
        
        # 绘制每个订单
        y = 130
        for i, order in enumerate(active_orders[:MAX_ORDERS]):
            # 订单背景
            order_rect = pygame.Rect(10, y, LEFT_PANEL_WIDTH - 20, 100)
            pygame.draw.rect(self._window, DARK_GRAY, order_rect)
            pygame.draw.rect(self._window, GRAY, order_rect, 1)
            
            # 订单类型标签
            order_type = order.get_order_type()
            type_label = order.get_type_label()
            type_color = self._order_type_colors.get(order_type, WHITE)
            
            if type_label:
                self._draw_text(
                    f"[{type_label}]",
                    20, y + 5, self._font_small, type_color
                )
            
            # 订单符号序列
            symbol_sequence = order.get_symbol_sequence()
            
            # 根据订单类型特殊显示
            if order_type == OrderType.REVERSE:
                # 反转订单：显示反转箭头
                symbols_text = " → ".join(symbol_sequence)
                self._draw_text(
                    symbols_text,
                    20, y + 25, self._font_small, WHITE
                )
                self._draw_text(
                    "← 倒序输入 ←",
                    20, y + 45, self._font_small, PURPLE
                )
            elif order_type == OrderType.REPEAT:
                # 重复订单：高亮重复项
                repeat_idx = order.get_repeat_index()
                display_symbols = []
                for idx, sym in enumerate(symbol_sequence):
                    if idx == repeat_idx:
                        display_symbols.append(f"[{sym}x2]")
                    else:
                        display_symbols.append(sym)
                symbols_text = " → ".join(display_symbols)
                self._draw_text(
                    symbols_text,
                    20, y + 25, self._font_small, WHITE
                )
                self._draw_text(
                    f"第{repeat_idx + 1}步需按2次",
                    20, y + 45, self._font_small, CYAN
                )
            elif order_type == OrderType.BRANCH:
                # 分支订单：显示两个选项
                branch_options = order.get_branch_options()
                if branch_options and len(branch_options) >= 2:
                    path1 = " → ".join(branch_options[0])
                    path2 = " → ".join(branch_options[1])
                    self._draw_text(
                        f"1. {path1}",
                        20, y + 25, self._font_small, WHITE
                    )
                    self._draw_text(
                        f"2. {path2}",
                        20, y + 45, self._font_small, WHITE
                    )
                    self._draw_text(
                        "任选其一完成",
                        20, y + 65, self._font_small, PINK
                    )
            else:
                # 普通订单
                symbols_text = " → ".join(symbol_sequence)
                self._draw_text(
                    symbols_text,
                    20, y + 25, self._font_small, WHITE
                )
            
            # 倒计时条
            progress = order.get_progress_percent()
            bar_width = LEFT_PANEL_WIDTH - 40
            bar_height = 15
            
            # 背景条
            pygame.draw.rect(
                self._window, GRAY,
                (20, y + 80, bar_width, bar_height)
            )
            
            # 进度条（根据剩余时间改变颜色）
            if progress > 0.5:
                bar_color = GREEN
            elif progress > 0.25:
                bar_color = YELLOW
            else:
                bar_color = RED
            
            pygame.draw.rect(
                self._window, bar_color,
                (20, y + 80, bar_width * progress, bar_height)
            )
            
            # 剩余时间数字
            remaining = order.get_remaining_time()
            self._draw_text(
                f"{remaining:.1f}秒",
                20, y + 65, self._font_small, LIGHT_GRAY
            )
            
            y += 110
    
    def _render_active_order(self, game):
        """渲染中间激活订单"""
        order_manager = game.get_order_manager()
        primary_order = order_manager.get_primary_order()
        input_handler = game.get_input_handler()
        rule_manager = game.get_rule_manager()
        
        if primary_order is None:
            # 没有订单时显示提示
            self._draw_text(
                "等待新订单...",
                LEFT_PANEL_WIDTH + CENTER_PANEL_WIDTH // 2,
                WINDOW_HEIGHT // 2 - 50,
                self._font_large, GRAY, center=True
            )
            return
        
        # 订单类型
        order_type = primary_order.get_order_type()
        type_label = primary_order.get_type_label()
        type_color = self._order_type_colors.get(order_type, WHITE)
        
        # 标题（含类型）
        title_text = "当前订单"
        if type_label:
            title_text += f"  [{type_label}]"
        
        self._draw_text(
            title_text,
            LEFT_PANEL_WIDTH + CENTER_PANEL_WIDTH // 2,
            120,
            self._font_large, type_color, center=True
        )
        
        # 获取显示的符号序列
        symbol_sequence = primary_order.get_symbol_sequence()
        
        # 根据订单类型确定实际需要显示的内容
        if order_type == OrderType.REVERSE:
            # 反转订单：显示实际需要输入的倒序
            actual_sequence = primary_order.get_actual_sequence()
            display_sequence = actual_sequence
            display_label = "实际输入（倒序）："
        elif order_type == OrderType.REPEAT:
            # 重复订单：显示带重复标记的序列
            actual_sequence = primary_order.get_actual_sequence()
            display_sequence = actual_sequence
            display_label = "实际输入（含重复）："
        elif order_type == OrderType.BRANCH:
            # 分支订单：显示两个选项
            branch_options = primary_order.get_branch_options()
            if branch_options and len(branch_options) >= 2:
                # 显示两个分支
                self._draw_branch_orders(primary_order, branch_options, game)
                return
            else:
                display_sequence = symbol_sequence
                display_label = ""
        else:
            display_sequence = symbol_sequence
            display_label = ""
        
        if display_label:
            self._draw_text(
                display_label,
                LEFT_PANEL_WIDTH + CENTER_PANEL_WIDTH // 2,
                170,
                self._font_small, type_color, center=True
            )
        
        # 计算每个符号的位置
        order_length = len(display_sequence)
        total_width = order_length * 80 + (order_length - 1) * 20
        start_x = LEFT_PANEL_WIDTH + (CENTER_PANEL_WIDTH - total_width) // 2
        y = WINDOW_HEIGHT // 2 - 40
        
        # 获取已输入的符号
        input_sequence = input_handler.get_input_sequence()
        input_symbols = [rule_manager.get_symbol_for_key(k) for k in input_sequence]
        
        # 绘制每个符号框
        for i, symbol in enumerate(display_sequence):
            x = start_x + i * 100
            
            # 检查是否已输入
            is_input = i < len(input_symbols)
            is_correct = is_input and input_symbols[i] == symbol
            
            # 背景颜色
            if is_input:
                if is_correct:
                    bg_color = GREEN
                else:
                    bg_color = RED
            else:
                bg_color = DARK_GRAY
            
            # 绘制框
            symbol_rect = pygame.Rect(x, y, 80, 80)
            pygame.draw.rect(self._window, bg_color, symbol_rect)
            pygame.draw.rect(self._window, WHITE, symbol_rect, 3)
            
            # 绘制符号
            symbol_color = self._symbol_colors.get(symbol, WHITE)
            self._draw_text(
                symbol,
                x + 40, y + 35,
                self._font_large, symbol_color, center=True
            )
            
            # 绘制对应按键（使用显示映射，可能是假的）
            if rule_manager.is_interference_active():
                # 干扰状态：显示干扰映射
                interference_map = rule_manager.get_interference_mapping()
                if interference_map:
                    key = interference_map.get(symbol)
                else:
                    key = rule_manager.get_display_key_for_symbol(symbol)
            else:
                # 正常状态：显示显示映射
                key = rule_manager.get_display_key_for_symbol(symbol)
            
            key_name = KEY_NAMES.get(key, "?")
            
            # 如果显示的是假规则，按键显示为问号或闪烁
            if rule_manager.is_display_false() and not rule_manager.is_interference_active():
                # 假规则：按键显示为红色问号
                self._draw_text(
                    "?",
                    x + 40, y + 65,
                    self._font_small, RED, center=True
                )
            else:
                self._draw_text(
                    f"按 {key_name}",
                    x + 40, y + 65,
                    self._font_small, LIGHT_GRAY, center=True
                )
        
        # 绘制箭头连接
        for i in range(order_length - 1):
            x = start_x + i * 100 + 80 + 10
            self._draw_text(
                "→",
                x, y + 35,
                self._font_large, WHITE
            )
    
    def _draw_branch_orders(self, order, branch_options, game):
        """绘制分支订单的两个选项"""
        rule_manager = game.get_rule_manager()
        input_handler = game.get_input_handler()
        
        # 获取输入序列
        input_sequence = input_handler.get_input_sequence()
        input_symbols = [rule_manager.get_symbol_for_key(k) for k in input_sequence]
        
        # 计算两个分支的位置
        y_start = 180
        
        for branch_idx, branch in enumerate(branch_options):
            # 分支标题
            self._draw_text(
                f"选项 {branch_idx + 1}:",
                LEFT_PANEL_WIDTH + 60,
                y_start + branch_idx * 120,
                self._font_medium, PINK
            )
            
            # 计算符号位置
            order_length = len(branch)
            total_width = order_length * 70 + (order_length - 1) * 15
            start_x = LEFT_PANEL_WIDTH + (CENTER_PANEL_WIDTH - total_width) // 2
            y = y_start + branch_idx * 120 + 30
            
            # 检查这个分支是否被部分匹配
            is_partial_match = True
            match_count = 0
            for i in range(min(len(input_symbols), len(branch))):
                if input_symbols[i] == branch[i]:
                    match_count += 1
                else:
                    is_partial_match = False
                    break
            
            # 绘制每个符号框
            for i, symbol in enumerate(branch):
                x = start_x + i * 85
                
                # 检查是否已输入
                is_input = i < len(input_symbols)
                is_correct = is_input and input_symbols[i] == symbol
                
                # 背景颜色
                if is_input:
                    if is_correct:
                        bg_color = GREEN
                    else:
                        bg_color = RED
                else:
                    bg_color = DARK_GRAY
                
                # 绘制框（比普通订单小一些）
                symbol_rect = pygame.Rect(x, y, 60, 60)
                pygame.draw.rect(self._window, bg_color, symbol_rect)
                pygame.draw.rect(self._window, WHITE, symbol_rect, 2)
                
                # 绘制符号
                symbol_color = self._symbol_colors.get(symbol, WHITE)
                self._draw_text(
                    symbol,
                    x + 30, y + 25,
                    self._font_medium, symbol_color, center=True
                )
                
                # 绘制按键
                if rule_manager.is_interference_active():
                    interference_map = rule_manager.get_interference_mapping()
                    if interference_map:
                        key = interference_map.get(symbol)
                    else:
                        key = rule_manager.get_display_key_for_symbol(symbol)
                else:
                    key = rule_manager.get_display_key_for_symbol(symbol)
                
                key_name = KEY_NAMES.get(key, "?")
                
                if rule_manager.is_display_false() and not rule_manager.is_interference_active():
                    self._draw_text(
                        "?",
                        x + 30, y + 45,
                        self._font_small, RED, center=True
                    )
                else:
                    self._draw_text(
                        key_name,
                        x + 30, y + 45,
                        self._font_small, LIGHT_GRAY, center=True
                    )
            
            # 绘制箭头
            for i in range(order_length - 1):
                x = start_x + i * 85 + 60 + 7
                self._draw_text(
                    "→",
                    x, y + 20,
                    self._font_medium, WHITE
                )
    
    def _render_rule_table(self, game):
        """渲染右侧规则表"""
        rule_manager = game.get_rule_manager()
        
        # 决定使用哪个映射
        if rule_manager.is_interference_active():
            # 干扰状态：使用干扰映射
            interference_map = rule_manager.get_interference_mapping()
            if interference_map:
                display_mapping = interference_map
            else:
                display_mapping = rule_manager.get_display_mapping()
        else:
            # 正常状态：使用显示映射（可能是假的）
            display_mapping = rule_manager.get_display_mapping()
        
        # 标题
        self._draw_text(
            "操作规则",
            WINDOW_WIDTH - RIGHT_PANEL_WIDTH + 10, 95,
            self._font_medium, WHITE
        )
        
        # 检查是否显示假规则
        is_false = rule_manager.is_display_false()
        is_interference = rule_manager.is_interference_active()
        
        if is_false and not is_interference:
            self._draw_text(
                "（可能是假的）",
                WINDOW_WIDTH - RIGHT_PANEL_WIDTH + 10, 125,
                self._font_small, RED
            )
        elif is_interference:
            self._draw_text(
                "（干扰中）",
                WINDOW_WIDTH - RIGHT_PANEL_WIDTH + 10, 125,
                self._font_small, PURPLE
            )
        else:
            self._draw_text(
                "（随时间变化）",
                WINDOW_WIDTH - RIGHT_PANEL_WIDTH + 10, 125,
                self._font_small, GRAY
            )
        
        # 绘制每个规则项
        y = 160
        for symbol in SYMBOLS:
            key = display_mapping.get(symbol)
            key_name = KEY_NAMES.get(key, "?")
            
            # 背景
            item_rect = pygame.Rect(
                WINDOW_WIDTH - RIGHT_PANEL_WIDTH + 10, 
                y, RIGHT_PANEL_WIDTH - 20, 50
            )
            pygame.draw.rect(self._window, DARK_GRAY, item_rect)
            pygame.draw.rect(self._window, GRAY, item_rect, 1)
            
            # 符号
            symbol_color = self._symbol_colors.get(symbol, WHITE)
            self._draw_text(
                symbol,
                WINDOW_WIDTH - RIGHT_PANEL_WIDTH + 30, y + 12,
                self._font_medium, symbol_color
            )
            
            # 箭头
            self._draw_text(
                "→",
                WINDOW_WIDTH - RIGHT_PANEL_WIDTH + 80, y + 12,
                self._font_medium, WHITE
            )
            
            # 按键颜色
            if is_false and not is_interference:
                # 假规则：红色边框和问号
                key_bg = DARK_GRAY
                key_border = RED
                display_key = "?"
            elif is_interference:
                # 干扰：紫色边框
                key_bg = DARK_GRAY
                key_border = PURPLE
                display_key = key_name
            else:
                key_bg = BLUE
                key_border = WHITE
                display_key = key_name
            
            # 按键（高亮显示）
            key_rect = pygame.Rect(
                WINDOW_WIDTH - RIGHT_PANEL_WIDTH + 110,
                y + 8, 50, 35
            )
            pygame.draw.rect(self._window, key_bg, key_rect)
            pygame.draw.rect(self._window, key_border, key_rect, 2)
            
            self._draw_text(
                display_key,
                WINDOW_WIDTH - RIGHT_PANEL_WIDTH + 135, y + 15,
                self._font_medium, WHITE, center=True
            )
            
            y += 60
        
        # 显示上次规则变化时间
        time_since_change = rule_manager.get_time_since_last_change()
        self._draw_text(
            f"规则稳定: {int(time_since_change)}秒",
            WINDOW_WIDTH - RIGHT_PANEL_WIDTH + 10,
            WINDOW_HEIGHT - BOTTOM_PANEL_HEIGHT - 40,
            self._font_small, GRAY
        )
        
        # 显示当前规则变化间隔
        current_interval = rule_manager.get_current_rule_interval()
        self._draw_text(
            f"变化间隔: {current_interval:.0f}秒",
            WINDOW_WIDTH - RIGHT_PANEL_WIDTH + 10,
            WINDOW_HEIGHT - BOTTOM_PANEL_HEIGHT - 20,
            self._font_small, GRAY
        )
    
    def _render_input_sequence(self, game):
        """渲染底部输入序列"""
        input_handler = game.get_input_handler()
        rule_manager = game.get_rule_manager()
        
        # 标题
        self._draw_text(
            "当前输入",
            20, WINDOW_HEIGHT - BOTTOM_PANEL_HEIGHT + 10,
            self._font_medium, WHITE
        )
        
        # 获取输入序列
        input_sequence = input_handler.get_input_sequence()
        input_symbols = [rule_manager.get_symbol_for_key(k) for k in input_sequence]
        
        # 计算位置
        total_width = len(input_symbols) * 60 + max(0, len(input_symbols) - 1) * 15
        start_x = WINDOW_WIDTH // 2 - total_width // 2
        y = WINDOW_HEIGHT - BOTTOM_PANEL_HEIGHT + 50
        
        # 如果没有输入，显示提示
        if not input_symbols:
            self._draw_text(
                "按 A/D/W/S 键输入...",
                WINDOW_WIDTH // 2, y + 20,
                self._font_medium, GRAY, center=True
            )
            return
        
        # 绘制已输入的符号
        current_time = time.time()
        last_key_time = input_handler.get_last_key_time()
        
        for i, (symbol, key) in enumerate(zip(input_symbols, input_sequence)):
            x = start_x + i * 75
            
            # 检查是否是最后一个输入（添加高亮效果）
            is_last = i == len(input_symbols) - 1
            time_since_last = current_time - last_key_time if is_last else 1.0
            
            # 背景颜色
            if is_last and time_since_last < INPUT_FEEDBACK_DURATION:
                bg_color = YELLOW
            else:
                bg_color = DARK_GRAY
            
            # 绘制框
            symbol_rect = pygame.Rect(x, y, 60, 60)
            pygame.draw.rect(self._window, bg_color, symbol_rect)
            pygame.draw.rect(self._window, WHITE, symbol_rect, 2)
            
            # 绘制符号
            symbol_color = self._symbol_colors.get(symbol, WHITE)
            self._draw_text(
                symbol,
                x + 30, y + 15,
                self._font_medium, symbol_color, center=True
            )
            
            # 绘制按键
            key_name = KEY_NAMES.get(key, "?")
            self._draw_text(
                key_name,
                x + 30, y + 40,
                self._font_small, LIGHT_GRAY, center=True
            )
    
    def _render_input_feedback(self, game):
        """渲染输入反馈效果"""
        current_time = time.time()
        
        # 正确输入反馈（绿色闪烁）
        correct_time = game.get_last_correct_input_time()
        if current_time - correct_time < INPUT_FEEDBACK_DURATION:
            elapsed = current_time - correct_time
            alpha = int((1 - elapsed / INPUT_FEEDBACK_DURATION) * 128)
            
            # 创建半透明表面
            feedback_surface = pygame.Surface((WINDOW_WIDTH, BOTTOM_PANEL_HEIGHT), pygame.SRCALPHA)
            feedback_surface.fill((0, 255, 0, alpha // 2))
            
            self._window.blit(feedback_surface, (0, WINDOW_HEIGHT - BOTTOM_PANEL_HEIGHT))
        
        # 错误输入反馈（已通过震动效果实现）
    
    def _render_rule_change_notice(self, game):
        """渲染规则变化提示"""
        rule_manager = game.get_rule_manager()
        
        if not rule_manager.is_change_notice_active():
            return
        
        # 计算透明度（淡出效果）
        remaining = rule_manager.get_notice_remaining_time()
        alpha = min(255, int((remaining / RULE_CHANGE_NOTICE_DURATION) * 255))
        
        # 检查是否是假规则
        is_false = rule_manager.is_display_false()
        
        # 创建半透明表面
        notice_surface = pygame.Surface((WINDOW_WIDTH, 180), pygame.SRCALPHA)
        notice_surface.fill((0, 0, 0, alpha))
        
        # 绘制提示文本
        font = pygame.font.SysFont("simhei", FONT_SIZE_XLARGE)
        
        if is_false:
            # 假规则提示：警告玩家
            text1 = font.render("规则已变化！", True, (255, 255, 0, alpha))
            text2 = font.render("提示可能是假的，请仔细判断！", True, (255, 100, 100, alpha))
            
            text_rect1 = text1.get_rect(center=(WINDOW_WIDTH // 2, 60))
            text_rect2 = text2.get_rect(center=(WINDOW_WIDTH // 2, 120))
            
            notice_surface.blit(text1, text_rect1)
            notice_surface.blit(text2, text_rect2)
        else:
            # 普通规则变化
            text = font.render("规则已变化！请注意查看右侧规则表", True, (255, 255, 0, alpha))
            text_rect = text.get_rect(center=(WINDOW_WIDTH // 2, 90))
            notice_surface.blit(text, text_rect)
        
        # 绘制到主窗口
        self._window.blit(notice_surface, (0, WINDOW_HEIGHT // 2 - 90))
    
    def _render_order_effects(self, game):
        """渲染订单完成/超时效果"""
        current_time = time.time()
        
        # 检查完成效果
        last_order, complete_time = game.get_last_completed_order()
        if last_order and current_time - complete_time < 1.0:
            elapsed = current_time - complete_time
            alpha = int((1.0 - elapsed) * 255)
            
            # 创建半透明表面
            effect_surface = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
            effect_surface.fill((0, 255, 0, alpha // 4))
            
            # 绘制成功文本
            font = pygame.font.SysFont("simhei", FONT_SIZE_XLARGE)
            
            # 显示订单类型
            order_type = last_order.get_order_type()
            type_text = ""
            if order_type != "normal":
                type_label = last_order.get_type_label()
                type_text = f"[{type_label}]"
            
            text = font.render(f"订单完成！{type_text} +分数", True, (0, 255, 0, alpha))
            text_rect = text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2))
            effect_surface.blit(text, text_rect)
            
            self._window.blit(effect_surface, (0, 0))
        
        # 检查超时效果
        timeout_orders, timeout_time = game.get_last_timeout_orders()
        if timeout_orders and current_time - timeout_time < 1.0:
            elapsed = current_time - timeout_time
            alpha = int((1.0 - elapsed) * 255)
            
            # 创建半透明表面
            effect_surface = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
            effect_surface.fill((255, 0, 0, alpha // 4))
            
            # 绘制失败文本
            font = pygame.font.SysFont("simhei", FONT_SIZE_XLARGE)
            text = font.render("订单超时！-生命 连击中断", True, (255, 0, 0, alpha))
            text_rect = text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2))
            effect_surface.blit(text, text_rect)
            
            self._window.blit(effect_surface, (0, 0))
    
    def _render_pause_overlay(self):
        """渲染暂停覆盖层"""
        # 半透明背景
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        
        # 暂停文本
        self._draw_text(
            "游戏暂停",
            WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 30,
            self._font_xlarge, WHITE, center=True
        )
        self._draw_text(
            "按 P 键继续",
            WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 30,
            self._font_medium, LIGHT_GRAY, center=True
        )
        
        self._window.blit(overlay, (0, 0))
    
    def _render_game_over(self, game):
        """渲染游戏结束界面"""
        # 半透明背景
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 220))
        
        # 游戏结束标题
        self._draw_text(
            "游戏结束",
            WINDOW_WIDTH // 2, WINDOW_HEIGHT // 4,
            self._font_xlarge, RED, center=True
        )
        
        # 最终统计
        stats = [
            f"最终得分: {game.get_score()}",
            f"完成订单: {game.get_orders_completed()}",
            f"最高连击: x{game.get_max_combo()}",
            f"最高倍率: x{min(MAX_COMBO_MULTIPLIER, 1.0 + game.get_max_combo() * COMBO_MULTIPLIER_BASE):.1f}",
            f"游戏时长: {int(game.get_elapsed_time() // 60)}分{int(game.get_elapsed_time() % 60)}秒"
        ]
        
        y = WINDOW_HEIGHT // 2 - 80
        for stat in stats:
            self._draw_text(
                stat,
                WINDOW_WIDTH // 2, y,
                self._font_large, WHITE, center=True
            )
            y += 50
        
        # 重新开始提示
        self._draw_text(
            "按 空格键 重新开始",
            WINDOW_WIDTH // 2, WINDOW_HEIGHT - 100,
            self._font_medium, LIGHT_GRAY, center=True
        )
        
        self._window.blit(overlay, (0, 0))
