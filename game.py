import time
from config import (
    INITIAL_LIVES, SCORE_PER_ORDER, COMBO_BONUS_MULTIPLIER, 
    MAX_COMBO, RULE_CHANGE_INTERVAL
)
from rule import RuleManager
from order import OrderManager
from input_handler import InputHandler


class GameState:
    """游戏状态"""
    MENU = "menu"
    PLAYING = "playing"
    PAUSED = "paused"
    GAME_OVER = "game_over"


class Game:
    """游戏主类：整合所有系统"""
    
    def __init__(self):
        # 游戏状态
        self._state = GameState.MENU
        self._start_time = 0
        self._elapsed_time = 0
        
        # 游戏核心系统
        self._rule_manager = RuleManager()
        self._order_manager = OrderManager()
        self._input_handler = InputHandler()
        
        # 游戏数据
        self._lives = INITIAL_LIVES
        self._score = 0
        self._combo = 0
        self._max_combo = 0
        self._orders_completed = 0
        
        # 最近完成的订单（用于UI显示成功效果）
        self._last_completed_order = None
        self._last_complete_time = 0
        
        # 最近超时的订单（用于UI显示失败效果）
        self._last_timeout_orders = []
        self._last_timeout_time = 0
        
        # 规则变化相关
        self._next_rule_change_time = RULE_CHANGE_INTERVAL
    
    def start_game(self):
        """开始新游戏"""
        self._state = GameState.PLAYING
        self._start_time = time.time()
        self._elapsed_time = 0
        self._lives = INITIAL_LIVES
        self._score = 0
        self._combo = 0
        self._max_combo = 0
        self._orders_completed = 0
        
        # 重置所有系统
        self._rule_manager = RuleManager()
        self._order_manager = OrderManager()
        self._input_handler = InputHandler()
        
        # 生成第一个订单
        self._order_manager.generate_order()
    
    def update(self):
        """更新游戏状态（每帧调用）"""
        if self._state != GameState.PLAYING:
            return
        
        current_time = time.time()
        self._elapsed_time = current_time - self._start_time
        
        # 1. 检查规则变化
        if self._rule_manager.should_change_rule():
            self._rule_manager.change_rule()
        
        # 2. 更新订单生成间隔
        self._order_manager.update_generate_interval(self._elapsed_time)
        
        # 3. 生成新订单
        if self._order_manager.should_generate_order():
            self._order_manager.generate_order()
        
        # 4. 检查订单超时
        timeout_orders = self._order_manager.check_timeouts()
        if timeout_orders:
            self._handle_timeouts(timeout_orders)
        
        # 5. 移除已完成的订单
        self._order_manager.remove_completed_orders()
    
    def handle_key_press(self, key):
        """处理按键输入
        
        Args:
            key: pygame按键常量
        
        Returns:
            bool: 是否触发了订单完成
        """
        if self._state != GameState.PLAYING:
            return False
        
        current_time = time.time()
        
        # 处理按键
        if not self._input_handler.handle_key_press(key, current_time):
            return False
        
        # 1. 获取所有活跃订单，按长度从长到短排序
        active_orders = self._order_manager.get_active_orders_sorted_by_length()
        if not active_orders:
            return False
        
        # 2. 遍历每个订单，独立检查
        for order in active_orders:
            # 3. 为每个订单独立获取与其长度匹配的输入序列（最近的N个输入）
            matching_sequence = self._input_handler.get_matching_sequence_for_order(order)
            
            # 4. 检查输入序列长度是否足够
            if len(matching_sequence) != order.get_length():
                continue
            
            # 5. 检查是否匹配
            if order.check_match(matching_sequence, self._rule_manager):
                # 6. 提前返回：一旦找到匹配的订单，立即处理完成并返回
                order.complete()
                self._handle_order_complete(order)
                self._input_handler.clear_input()
                return True
        
        return False
    
    def _handle_order_complete(self, order):
        """处理订单完成
        
        Args:
            order: 完成的订单
        """
        # 计算得分（基础分 + 连击加成）
        base_score = SCORE_PER_ORDER
        combo_bonus = int(base_score * self._combo * COMBO_BONUS_MULTIPLIER)
        total_score = base_score + combo_bonus
        
        # 更新分数和连击
        self._score += total_score
        self._combo = min(self._combo + 1, MAX_COMBO)
        self._max_combo = max(self._max_combo, self._combo)
        self._orders_completed += 1
        
        # 记录完成信息
        self._last_completed_order = order
        self._last_complete_time = time.time()
    
    def _handle_timeouts(self, timeout_orders):
        """处理订单超时
        
        Args:
            timeout_orders: 超时的订单列表
        """
        # 扣除生命值
        self._lives -= len(timeout_orders)
        
        # 重置连击
        self._combo = 0
        
        # 记录超时信息
        self._last_timeout_orders = timeout_orders
        self._last_timeout_time = time.time()
        
        # 检查游戏结束
        if self._lives <= 0:
            self._state = GameState.GAME_OVER
    
    def get_state(self):
        """获取当前游戏状态"""
        return self._state
    
    def get_lives(self):
        """获取当前生命值"""
        return self._lives
    
    def get_score(self):
        """获取当前分数"""
        return self._score
    
    def get_combo(self):
        """获取当前连击数"""
        return self._combo
    
    def get_max_combo(self):
        """获取最高连击数"""
        return self._max_combo
    
    def get_orders_completed(self):
        """获取完成的订单数"""
        return self._orders_completed
    
    def get_elapsed_time(self):
        """获取游戏运行时间"""
        return self._elapsed_time
    
    def get_rule_manager(self):
        """获取规则管理器"""
        return self._rule_manager
    
    def get_order_manager(self):
        """获取订单管理器"""
        return self._order_manager
    
    def get_input_handler(self):
        """获取输入处理器"""
        return self._input_handler
    
    def get_last_completed_order(self):
        """获取最近完成的订单"""
        return self._last_completed_order, self._last_complete_time
    
    def get_last_timeout_orders(self):
        """获取最近超时的订单"""
        return self._last_timeout_orders, self._last_timeout_time
    
    def set_state(self, state):
        """设置游戏状态（用于菜单、暂停等）"""
        self._state = state
    
    def toggle_pause(self):
        """切换暂停状态"""
        if self._state == GameState.PLAYING:
            self._state = GameState.PAUSED
        elif self._state == GameState.PAUSED:
            self._state = GameState.PLAYING
