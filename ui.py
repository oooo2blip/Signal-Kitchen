import pygame
import time
from config import (
    WINDOW_WIDTH, WINDOW_HEIGHT,
    LEFT_PANEL_WIDTH, RIGHT_PANEL_WIDTH, CENTER_PANEL_WIDTH, BOTTOM_PANEL_HEIGHT,
    FONT_SIZE_SMALL, FONT_SIZE_MEDIUM, FONT_SIZE_LARGE, FONT_SIZE_XLARGE,
    WHITE, BLACK, GRAY, LIGHT_GRAY, DARK_GRAY,
    RED, GREEN, BLUE, YELLOW, ORANGE, PURPLE, CYAN, PINK,
    KEY_NAMES, SYMBOLS, MAX_ORDERS, INITIAL_LIVES, RULE_CHANGE_NOTICE_DURATION
)
from game import GameState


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
        
        # 动画效果时间
        self._effect_duration = 1.0
    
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
    
    def render(self, game):
        """渲染游戏界面
        
        Args:
            game: Game对象
        """
        # 填充背景
        self._window.fill(BLACK)
        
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
            "注意：规则会随时间变化，请留意右侧规则表！"
        ]
        
        y = WINDOW_HEIGHT // 2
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
        
        # 连击
        combo = game.get_combo()
        if combo > 0:
            self._draw_text(
                f"连击: x{combo}",
                WINDOW_WIDTH // 2 - 60, 30, self._font_large, ORANGE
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
            order_rect = pygame.Rect(10, y, LEFT_PANEL_WIDTH - 20, 80)
            pygame.draw.rect(self._window, DARK_GRAY, order_rect)
            pygame.draw.rect(self._window, GRAY, order_rect, 1)
            
            # 订单符号序列
            symbol_sequence = order.get_symbol_sequence()
            symbols_text = " → ".join(symbol_sequence)
            self._draw_text(
                symbols_text,
                20, y + 10, self._font_small, WHITE
            )
            
            # 倒计时条
            progress = order.get_progress_percent()
            bar_width = LEFT_PANEL_WIDTH - 40
            bar_height = 15
            
            # 背景条
            pygame.draw.rect(
                self._window, GRAY,
                (20, y + 50, bar_width, bar_height)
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
                (20, y + 50, bar_width * progress, bar_height)
            )
            
            # 剩余时间数字
            remaining = order.get_remaining_time()
            self._draw_text(
                f"{remaining:.1f}秒",
                20, y + 35, self._font_small, LIGHT_GRAY
            )
            
            y += 90
    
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
        
        # 标题
        self._draw_text(
            "当前订单",
            LEFT_PANEL_WIDTH + CENTER_PANEL_WIDTH // 2,
            120,
            self._font_large, CYAN, center=True
        )
        
        # 获取订单符号序列
        symbol_sequence = primary_order.get_symbol_sequence()
        order_length = len(symbol_sequence)
        
        # 计算每个符号的位置
        total_width = order_length * 80 + (order_length - 1) * 20
        start_x = LEFT_PANEL_WIDTH + (CENTER_PANEL_WIDTH - total_width) // 2
        y = WINDOW_HEIGHT // 2 - 40
        
        # 获取已输入的符号
        input_sequence = input_handler.get_input_sequence()
        input_symbols = [rule_manager.get_symbol_for_key(k) for k in input_sequence]
        
        # 绘制每个符号框
        for i, symbol in enumerate(symbol_sequence):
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
            
            # 绘制对应按键（显示在符号下方）
            key = rule_manager.get_key_for_symbol(symbol)
            key_name = KEY_NAMES.get(key, "?")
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
    
    def _render_rule_table(self, game):
        """渲染右侧规则表"""
        rule_manager = game.get_rule_manager()
        symbol_to_key = rule_manager.get_symbol_to_key_mapping()
        
        # 标题
        self._draw_text(
            "操作规则",
            WINDOW_WIDTH - RIGHT_PANEL_WIDTH + 10, 95,
            self._font_medium, WHITE
        )
        
        # 提示规则会变化
        self._draw_text(
            "（随时间变化）",
            WINDOW_WIDTH - RIGHT_PANEL_WIDTH + 10, 125,
            self._font_small, GRAY
        )
        
        # 绘制每个规则项
        y = 160
        for symbol in SYMBOLS:
            key = symbol_to_key.get(symbol)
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
            
            # 按键（高亮显示）
            key_rect = pygame.Rect(
                WINDOW_WIDTH - RIGHT_PANEL_WIDTH + 110,
                y + 8, 50, 35
            )
            pygame.draw.rect(self._window, BLUE, key_rect)
            pygame.draw.rect(self._window, WHITE, key_rect, 2)
            
            self._draw_text(
                key_name,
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
            if is_last and time_since_last < 0.3:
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
    
    def _render_rule_change_notice(self, game):
        """渲染规则变化提示"""
        rule_manager = game.get_rule_manager()
        
        if not rule_manager.is_change_notice_active():
            return
        
        # 计算透明度（淡出效果）
        remaining = rule_manager.get_notice_remaining_time()
        alpha = min(255, int((remaining / RULE_CHANGE_NOTICE_DURATION) * 255))
        
        # 创建半透明表面
        notice_surface = pygame.Surface((WINDOW_WIDTH, 150), pygame.SRCALPHA)
        notice_surface.fill((0, 0, 0, alpha))
        
        # 绘制提示文本
        font = pygame.font.SysFont("simhei", FONT_SIZE_XLARGE)
        text = font.render("规则已变化！请注意查看右侧规则表", True, (255, 255, 0, alpha))
        text_rect = text.get_rect(center=(WINDOW_WIDTH // 2, 75))
        notice_surface.blit(text, text_rect)
        
        # 绘制到主窗口
        self._window.blit(notice_surface, (0, WINDOW_HEIGHT // 2 - 75))
    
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
            text = font.render("订单完成！", True, (0, 255, 0, alpha))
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
            text = font.render("订单超时！", True, (255, 0, 0, alpha))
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
            f"游戏时长: {int(game.get_elapsed_time() // 60)}分{int(game.get_elapsed_time() % 60)}秒"
        ]
        
        y = WINDOW_HEIGHT // 2 - 60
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
