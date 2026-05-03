import random
import time
from config import (
    SYMBOLS, ORDER_DURATION, MAX_ORDERS, 
    MIN_ORDER_LENGTH, MAX_ORDER_LENGTH
)


class Order:
    """单个订单类"""
    
    def __init__(self, symbol_sequence=None):
        """初始化订单
        
        Args:
            symbol_sequence: 符号序列，如果为None则随机生成
        """
        if symbol_sequence is None:
            # 随机生成符号序列
            length = random.randint(MIN_ORDER_LENGTH, MAX_ORDER_LENGTH)
            self._symbol_sequence = random.choices(SYMBOLS, k=length)
        else:
            self._symbol_sequence = symbol_sequence
        
        self._create_time = time.time()
        self._status = "pending"  # pending, completed, timeout
        self._complete_time = None
    
    def get_symbol_sequence(self):
        """获取订单的符号序列"""
        return self._symbol_sequence.copy()
    
    def get_length(self):
        """获取订单长度"""
        return len(self._symbol_sequence)
    
    def get_remaining_time(self):
        """获取剩余时间"""
        if self._status != "pending":
            return 0
        elapsed = time.time() - self._create_time
        return max(0, ORDER_DURATION - elapsed)
    
    def get_progress_percent(self):
        """获取倒计时进度百分比（用于UI显示）"""
        if self._status != "pending":
            return 1.0 if self._status == "timeout" else 0.0
        remaining = self.get_remaining_time()
        return remaining / ORDER_DURATION
    
    def is_timeout(self):
        """检查订单是否超时"""
        if self._status == "timeout":
            return True
        if self.get_remaining_time() <= 0:
            self._status = "timeout"
            return True
        return False
    
    def check_match(self, input_sequence, rule_manager):
        """检查输入序列是否匹配当前订单
        
        Args:
            input_sequence: 玩家输入的按键序列
            rule_manager: 规则管理器，用于按键到符号的映射
        
        Returns:
            bool: 是否匹配
        """
        if len(input_sequence) != len(self._symbol_sequence):
            return False
        
        for i, key in enumerate(input_sequence):
            symbol = rule_manager.get_symbol_for_key(key)
            if symbol != self._symbol_sequence[i]:
                return False
        
        return True
    
    def complete(self):
        """标记订单为完成"""
        self._status = "completed"
        self._complete_time = time.time()
    
    def get_status(self):
        """获取订单状态"""
        return self._status
    
    def get_create_time(self):
        """获取订单创建时间"""
        return self._create_time


class OrderManager:
    """订单管理器"""
    
    def __init__(self):
        self._orders = []
        self._last_generate_time = 0
        self._generate_interval = 8.0  # 初始订单生成间隔
    
    def generate_order(self):
        """生成新订单（如果还有空位）"""
        if len(self._orders) >= MAX_ORDERS:
            return None
        
        new_order = Order()
        self._orders.append(new_order)
        self._last_generate_time = time.time()
        return new_order
    
    def should_generate_order(self):
        """检查是否应该生成新订单"""
        # 有空位且距离上次生成足够时间
        if len(self._orders) >= MAX_ORDERS:
            return False
        
        current_time = time.time()
        return current_time - self._last_generate_time >= self._generate_interval
    
    def get_active_orders(self):
        """获取所有活跃订单（pending状态）"""
        return [order for order in self._orders if order.get_status() == "pending"]
    
    def get_all_orders(self):
        """获取所有订单"""
        return self._orders.copy()
    
    def get_primary_order(self):
        """获取主要订单（第一个待处理的订单）"""
        active_orders = self.get_active_orders()
        if active_orders:
            # 返回剩余时间最少的订单，或者按创建时间排序
            return min(active_orders, key=lambda o: o.get_remaining_time())
        return None
    
    def get_active_orders_sorted_by_length(self):
        """获取所有活跃订单，按长度从长到短排序
        
        Returns:
            list: 排序后的订单列表（长度相同则按剩余时间从少到多排序）
        """
        active_orders = self.get_active_orders()
        return sorted(
            active_orders, 
            key=lambda o: (-o.get_length(), o.get_remaining_time())
        )
    
    def check_input_match(self, input_sequence, rule_manager):
        """检查输入序列是否匹配任何活跃订单
        
        Args:
            input_sequence: 玩家输入的按键序列
            rule_manager: 规则管理器
        
        Returns:
            Order|None: 匹配的订单，如果没有匹配则返回None
        """
        active_orders = self.get_active_orders()
        
        for order in active_orders:
            if order.check_match(input_sequence, rule_manager):
                order.complete()
                return order
        
        return None
    
    def remove_completed_orders(self):
        """移除已完成的订单"""
        self._orders = [
            order for order in self._orders 
            if order.get_status() == "pending"
        ]
    
    def check_timeouts(self):
        """检查超时订单
        
        Returns:
            list: 刚刚超时的订单列表
        """
        timeout_orders = []
        for order in self._orders:
            if order.get_status() == "pending" and order.is_timeout():
                timeout_orders.append(order)
        
        # 从订单列表中移除超时订单
        self._orders = [
            order for order in self._orders 
            if order.get_status() != "timeout"
        ]
        
        return timeout_orders
    
    def get_order_count(self):
        """获取当前订单数量"""
        return len(self._orders)
    
    def update_generate_interval(self, game_time):
        """随着游戏推进，缩短订单生成间隔"""
        # 游戏进行越久，订单生成越快
        base_interval = 8.0
        min_interval = 3.0
        self._generate_interval = max(
            min_interval, 
            base_interval - (game_time / 60.0) * 2.0
        )
