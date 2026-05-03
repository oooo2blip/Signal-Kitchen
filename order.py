import random
import time
from config import (
    SYMBOLS, ORDER_DURATION, MAX_ORDERS, 
    MIN_ORDER_LENGTH, MAX_ORDER_LENGTH,
    BASE_ORDER_INTERVAL, MIN_ORDER_INTERVAL
)


class OrderType:
    """订单类型"""
    NORMAL = "normal"
    REVERSE = "reverse"  # 反转订单
    REPEAT = "repeat"    # 重复订单
    BRANCH = "branch"    # 分支订单


class Order:
    """单个订单类"""
    
    def __init__(self, symbol_sequence=None, order_type=OrderType.NORMAL, 
                 repeat_index=-1, branch_options=None):
        """初始化订单
        
        Args:
            symbol_sequence: 符号序列，如果为None则随机生成
            order_type: 订单类型
            repeat_index: 重复订单中需要重复的索引
            branch_options: 分支订单的选项列表 [(path1), (path2)]
        """
        self._order_type = order_type
        self._repeat_index = repeat_index
        self._branch_options = branch_options or []
        self._selected_branch = None  # 玩家选择的分支路径
        
        if symbol_sequence is None:
            # 根据订单类型生成序列
            self._symbol_sequence = self._generate_sequence_by_type()
        else:
            self._symbol_sequence = symbol_sequence
        
        # 计算实际需要输入的长度
        self._actual_length = self._calculate_actual_length()
        
        self._create_time = time.time()
        self._status = "pending"  # pending, completed, timeout
        self._complete_time = None
    
    def _generate_sequence_by_type(self):
        """根据订单类型生成符号序列"""
        length = random.randint(MIN_ORDER_LENGTH, MAX_ORDER_LENGTH)
        
        if self._order_type == OrderType.NORMAL:
            return random.choices(SYMBOLS, k=length)
        
        elif self._order_type == OrderType.REVERSE:
            # 反转订单：显示的序列是倒序的，实际需要按倒序输入
            return random.choices(SYMBOLS, k=length)
        
        elif self._order_type == OrderType.REPEAT:
            # 重复订单：某一步需要执行两次
            sequence = random.choices(SYMBOLS, k=length)
            # 随机选择一个索引作为重复项（除了最后一个）
            if length > 1:
                self._repeat_index = random.randint(0, length - 2)
            else:
                self._repeat_index = 0
            return sequence
        
        elif self._order_type == OrderType.BRANCH:
            # 分支订单：有两个可选路径
            # 基础序列
            base_sequence = random.choices(SYMBOLS, k=max(1, length - 1))
            # 分支点：在第一个位置提供两个选项
            branch_symbol1 = random.choice(SYMBOLS)
            branch_symbol2 = random.choice([s for s in SYMBOLS if s != branch_symbol1])
            
            # 构建两个分支路径
            path1 = [branch_symbol1] + base_sequence
            path2 = [branch_symbol2] + base_sequence
            
            self._branch_options = [path1, path2]
            
            # 显示序列使用第一个路径作为基准
            return path1
        
        return random.choices(SYMBOLS, k=length)
    
    def _calculate_actual_length(self):
        """计算实际需要输入的长度"""
        if self._order_type == OrderType.REPEAT and self._repeat_index >= 0:
            # 重复订单需要多输入一次
            return len(self._symbol_sequence) + 1
        elif self._order_type == OrderType.BRANCH and self._branch_options:
            # 分支订单的长度是任意一个分支的长度
            return len(self._branch_options[0])
        else:
            return len(self._symbol_sequence)
    
    def get_order_type(self):
        """获取订单类型"""
        return self._order_type
    
    def get_repeat_index(self):
        """获取重复索引"""
        return self._repeat_index
    
    def get_branch_options(self):
        """获取分支选项"""
        return self._branch_options
    
    def get_selected_branch(self):
        """获取玩家选择的分支"""
        return self._selected_branch
    
    def get_symbol_sequence(self):
        """获取订单的符号序列（用于显示）"""
        return self._symbol_sequence.copy()
    
    def get_actual_sequence(self, branch_choice=0):
        """获取实际需要输入的序列
        
        Args:
            branch_choice: 分支选择（仅用于分支订单）
        """
        if self._order_type == OrderType.REVERSE:
            # 反转订单：实际需要输入倒序
            return list(reversed(self._symbol_sequence))
        
        elif self._order_type == OrderType.REPEAT:
            # 重复订单：在指定位置插入重复项
            if 0 <= self._repeat_index < len(self._symbol_sequence):
                sequence = self._symbol_sequence[:self._repeat_index + 1]
                sequence.append(self._symbol_sequence[self._repeat_index])
                sequence.extend(self._symbol_sequence[self._repeat_index + 1:])
                return sequence
            return self._symbol_sequence.copy()
        
        elif self._order_type == OrderType.BRANCH:
            # 分支订单：返回选择的分支
            if self._branch_options and 0 <= branch_choice < len(self._branch_options):
                return self._branch_options[branch_choice].copy()
            return self._symbol_sequence.copy()
        
        else:
            return self._symbol_sequence.copy()
    
    def get_length(self):
        """获取订单长度（实际需要输入的长度）"""
        return self._actual_length
    
    def get_display_length(self):
        """获取显示用的长度"""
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
        # 将输入按键转换为符号
        input_symbols = [rule_manager.get_symbol_for_key(key) for key in input_sequence]
        
        if self._order_type == OrderType.BRANCH:
            # 分支订单：检查是否匹配任意一个分支
            for i, branch in enumerate(self._branch_options):
                if len(input_symbols) == len(branch):
                    if all(input_symbols[j] == branch[j] for j in range(len(branch))):
                        self._selected_branch = i
                        return True
            return False
        
        else:
            # 其他订单类型：检查实际序列
            actual_sequence = self.get_actual_sequence()
            
            if len(input_symbols) != len(actual_sequence):
                return False
            
            return all(input_symbols[i] == actual_sequence[i] for i in range(len(input_symbols)))
    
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
    
    def get_type_label(self):
        """获取订单类型标签（用于UI显示）"""
        if self._order_type == OrderType.REVERSE:
            return "反转"
        elif self._order_type == OrderType.REPEAT:
            return "重复"
        elif self._order_type == OrderType.BRANCH:
            return "分支"
        return ""


class OrderManager:
    """订单管理器"""
    
    def __init__(self):
        self._orders = []
        self._last_generate_time = 0
        self._generate_interval = BASE_ORDER_INTERVAL  # 初始订单生成间隔
    
    def generate_order(self, special_chance=0.0):
        """生成新订单（如果还有空位）
        
        Args:
            special_chance: 生成特殊订单的概率（0.0-1.0）
        """
        if len(self._orders) >= MAX_ORDERS:
            return None
        
        # 决定订单类型
        if random.random() < special_chance:
            # 生成特殊订单
            special_types = [OrderType.REVERSE, OrderType.REPEAT, OrderType.BRANCH]
            order_type = random.choice(special_types)
        else:
            order_type = OrderType.NORMAL
        
        new_order = Order(order_type=order_type)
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
        time_factor = min(1.0, game_time / 180.0)  # 3分钟内达到最大难度
        interval_reduction = (BASE_ORDER_INTERVAL - MIN_ORDER_INTERVAL) * time_factor
        self._generate_interval = BASE_ORDER_INTERVAL - interval_reduction
    
    def get_generate_interval(self):
        """获取当前订单生成间隔"""
        return self._generate_interval
