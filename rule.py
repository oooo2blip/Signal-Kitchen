import random
import time
from config import SYMBOLS, KEYS, RULE_CHANGE_INTERVAL, RULE_CHANGE_NOTICE_DURATION


class RuleManager:
    """规则管理器：负责符号到按键的映射以及规则变化"""
    
    def __init__(self):
        # 初始化默认映射：切->A, 翻->D, 加热->W, 装盘->S
        self._symbol_to_key = dict(zip(SYMBOLS, KEYS))
        self._key_to_symbol = {v: k for k, v in self._symbol_to_key.items()}
        
        # 规则变化相关
        self._last_change_time = time.time()
        self._change_notice_active = False
        self._notice_start_time = 0
        self._previous_mapping = None
        
        # 规则变化历史，用于避免重复
        self._last_mappings = [self._symbol_to_key.copy()]
    
    def get_key_for_symbol(self, symbol):
        """根据符号获取对应的按键"""
        return self._symbol_to_key.get(symbol)
    
    def get_symbol_for_key(self, key):
        """根据按键获取对应的符号"""
        return self._key_to_symbol.get(key)
    
    def get_symbol_to_key_mapping(self):
        """获取完整的符号到按键映射"""
        return self._symbol_to_key.copy()
    
    def get_key_to_symbol_mapping(self):
        """获取完整的按键到符号映射"""
        return self._key_to_symbol.copy()
    
    def should_change_rule(self):
        """检查是否应该改变规则"""
        current_time = time.time()
        return current_time - self._last_change_time >= RULE_CHANGE_INTERVAL
    
    def change_rule(self):
        """随机改变规则映射"""
        # 保存当前映射作为之前的映射
        self._previous_mapping = self._symbol_to_key.copy()
        
        # 生成新的随机映射
        while True:
            shuffled_keys = KEYS.copy()
            random.shuffle(shuffled_keys)
            new_mapping = dict(zip(SYMBOLS, shuffled_keys))
            
            # 确保新映射与最近的映射不同
            is_different = True
            for mapping in self._last_mappings:
                if new_mapping == mapping:
                    is_different = False
                    break
            
            if is_different:
                break
        
        # 更新映射
        self._symbol_to_key = new_mapping
        self._key_to_symbol = {v: k for k, v in self._symbol_to_key.items()}
        
        # 更新时间和历史
        self._last_change_time = time.time()
        self._last_mappings.append(self._symbol_to_key.copy())
        if len(self._last_mappings) > 3:
            self._last_mappings.pop(0)
        
        # 激活提示
        self._change_notice_active = True
        self._notice_start_time = time.time()
    
    def is_change_notice_active(self):
        """检查规则变化提示是否激活"""
        if self._change_notice_active:
            current_time = time.time()
            if current_time - self._notice_start_time >= RULE_CHANGE_NOTICE_DURATION:
                self._change_notice_active = False
        return self._change_notice_active
    
    def get_notice_remaining_time(self):
        """获取提示剩余时间"""
        if not self._change_notice_active:
            return 0
        return max(0, RULE_CHANGE_NOTICE_DURATION - (time.time() - self._notice_start_time))
    
    def get_previous_mapping(self):
        """获取之前的映射（用于对比显示变化）"""
        return self._previous_mapping
    
    def get_time_since_last_change(self):
        """获取距离上次规则变化的时间"""
        return time.time() - self._last_change_time
    
    def get_time_until_next_change(self):
        """获取距离下次规则变化的时间"""
        return max(0, RULE_CHANGE_INTERVAL - self.get_time_since_last_change())
