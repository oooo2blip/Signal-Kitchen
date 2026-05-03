from config import KEYS, MAX_ORDER_LENGTH


class InputHandler:
    """输入处理器：管理玩家的输入序列"""
    
    def __init__(self):
        # 按键序列（存储pygame的按键常量）
        self._input_sequence = []
        # 最大输入长度（不超过最大订单长度）
        self._max_length = MAX_ORDER_LENGTH
        # 最后一次输入的按键（用于UI高亮显示）
        self._last_key = None
        # 最后一次输入的时间（用于动画效果）
        self._last_key_time = 0
        
        # 有效按键集合
        self._valid_keys = set(KEYS)
    
    def handle_key_press(self, key, current_time):
        """处理按键按下
        
        Args:
            key: pygame的按键常量
            current_time: 当前时间（用于记录按键时间）
        
        Returns:
            bool: 是否是有效按键
        """
        if key not in self._valid_keys:
            return False
        
        # 添加到输入序列，如果已满则替换第一个
        if len(self._input_sequence) >= self._max_length:
            self._input_sequence.pop(0)
        
        self._input_sequence.append(key)
        self._last_key = key
        self._last_key_time = current_time
        
        return True
    
    def get_input_sequence(self):
        """获取当前输入序列"""
        return self._input_sequence.copy()
    
    def get_input_length(self):
        """获取当前输入序列长度"""
        return len(self._input_sequence)
    
    def clear_input(self):
        """清除输入序列"""
        self._input_sequence = []
    
    def get_last_key(self):
        """获取最后一次输入的按键"""
        return self._last_key
    
    def get_last_key_time(self):
        """获取最后一次输入的时间"""
        return self._last_key_time
    
    def is_sequence_full(self):
        """检查输入序列是否已满"""
        return len(self._input_sequence) >= self._max_length
    
    def has_enough_for_order(self, order):
        """检查输入序列长度是否足够匹配订单
        
        Args:
            order: Order对象
        
        Returns:
            bool: 是否足够
        """
        return len(self._input_sequence) >= order.get_length()
    
    def get_matching_sequence_for_order(self, order):
        """获取与订单长度匹配的子序列（最近的N个输入）
        
        Args:
            order: Order对象
        
        Returns:
            list: 匹配长度的子序列，如果长度不足则返回整个序列
        """
        order_length = order.get_length()
        if len(self._input_sequence) >= order_length:
            return self._input_sequence[-order_length:]
        return self._input_sequence
    
    def check_partial_match(self, order, rule_manager):
        """检查输入序列是否与订单部分匹配
        
        Args:
            order: Order对象
            rule_manager: 规则管理器
        
        Returns:
            tuple: (是否匹配, 匹配的数量)
        """
        order_sequence = order.get_symbol_sequence()
        input_length = len(self._input_sequence)
        
        if input_length == 0:
            return (True, 0)
        
        # 只检查最近的输入
        match_count = 0
        for i in range(min(input_length, len(order_sequence))):
            input_key = self._input_sequence[i]
            input_symbol = rule_manager.get_symbol_for_key(input_key)
            if input_symbol == order_sequence[i]:
                match_count += 1
            else:
                # 部分匹配中断，返回已匹配的数量
                return (False, match_count)
        
        # 完全匹配或部分匹配到输入长度
        return (True, match_count)
    
    def get_symbol_sequence(self, rule_manager):
        """将按键序列转换为符号序列（用于UI显示）
        
        Args:
            rule_manager: 规则管理器
        
        Returns:
            list: 符号序列
        """
        return [
            rule_manager.get_symbol_for_key(key) 
            for key in self._input_sequence
        ]
