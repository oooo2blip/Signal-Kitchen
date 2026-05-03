import random
import time
from config import (
    SYMBOLS, KEYS, 
    BASE_RULE_CHANGE_INTERVAL, MIN_RULE_CHANGE_INTERVAL,
    RULE_CHANGE_NOTICE_DURATION, FALSE_RULE_CHANCE, RULE_HINT_DURATION
)


class RuleManager:
    """规则管理器：负责符号到按键的映射以及规则变化"""
    
    def __init__(self):
        # 初始化默认映射：切->A, 翻->D, 加热->W, 装盘->S
        self._symbol_to_key = dict(zip(SYMBOLS, KEYS))
        self._key_to_symbol = {v: k for k, v in self._symbol_to_key.items()}
        
        # 显示用的映射（可能是假的，用于真假规则提示）
        self._display_symbol_to_key = self._symbol_to_key.copy()
        self._display_key_to_symbol = {v: k for k, v in self._display_symbol_to_key.items()}
        
        # 规则变化相关
        self._last_change_time = time.time()
        self._change_notice_active = False
        self._notice_start_time = 0
        self._previous_mapping = None
        
        # 规则变化历史，用于避免重复
        self._last_mappings = [self._symbol_to_key.copy()]
        
        # 真假提示相关
        self._is_display_false = False  # 当前是否显示假规则
        self._false_hint_start_time = 0  # 假提示开始时间
        self._false_hint_active = False  # 假提示是否激活
        
        # 干扰状态
        self._interference_active = False
        self._interference_start_time = 0
        self._last_interference_time = time.time()
        
        # 动态难度调整
        self._current_rule_interval = BASE_RULE_CHANGE_INTERVAL
    
    def get_key_for_symbol(self, symbol):
        """根据符号获取对应的按键（真实映射）"""
        return self._symbol_to_key.get(symbol)
    
    def get_symbol_for_key(self, key):
        """根据按键获取对应的符号（真实映射）"""
        return self._key_to_symbol.get(key)
    
    def get_display_key_for_symbol(self, symbol):
        """根据符号获取显示用的按键（可能是假的）"""
        return self._display_symbol_to_key.get(symbol)
    
    def get_display_symbol_for_key(self, key):
        """根据按键获取显示用的符号（可能是假的）"""
        return self._display_key_to_symbol.get(key)
    
    def get_symbol_to_key_mapping(self):
        """获取完整的符号到按键映射（真实映射）"""
        return self._symbol_to_key.copy()
    
    def get_key_to_symbol_mapping(self):
        """获取完整的按键到符号映射（真实映射）"""
        return self._key_to_symbol.copy()
    
    def get_display_mapping(self):
        """获取显示用的映射（可能是假的）"""
        return self._display_symbol_to_key.copy()
    
    def is_display_false(self):
        """检查当前是否显示假规则"""
        return self._is_display_false
    
    def should_change_rule(self):
        """检查是否应该改变规则"""
        current_time = time.time()
        return current_time - self._last_change_time >= self._current_rule_interval
    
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
        
        # 更新真实映射
        self._symbol_to_key = new_mapping
        self._key_to_symbol = {v: k for k, v in self._symbol_to_key.items()}
        
        # 决定是否显示假规则（50%概率）
        self._is_display_false = random.random() < FALSE_RULE_CHANCE
        
        if self._is_display_false:
            # 生成假的显示映射（与真实映射不同）
            while True:
                shuffled_keys_false = KEYS.copy()
                random.shuffle(shuffled_keys_false)
                false_mapping = dict(zip(SYMBOLS, shuffled_keys_false))
                
                # 确保假映射与真实映射不同
                if false_mapping != self._symbol_to_key:
                    break
            
            self._display_symbol_to_key = false_mapping
            self._display_key_to_symbol = {v: k for k, v in self._display_symbol_to_key.items()}
            self._false_hint_active = True
            self._false_hint_start_time = time.time()
        else:
            # 显示真实映射
            self._display_symbol_to_key = self._symbol_to_key.copy()
            self._display_key_to_symbol = self._key_to_symbol.copy()
            self._false_hint_active = False
        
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
    
    def is_false_hint_active(self):
        """检查假提示是否激活（用于UI显示警告）"""
        if self._false_hint_active:
            current_time = time.time()
            if current_time - self._false_hint_start_time >= RULE_HINT_DURATION:
                self._false_hint_active = False
        return self._false_hint_active
    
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
        return max(0, self._current_rule_interval - self.get_time_since_last_change())
    
    def update_difficulty(self, game_time):
        """根据游戏时间更新规则变化间隔（难度动态提升）
        
        Args:
            game_time: 游戏已进行的时间（秒）
        """
        # 游戏越久，规则变化越频繁
        time_factor = min(1.0, game_time / 180.0)  # 3分钟内达到最大难度
        interval_reduction = (BASE_RULE_CHANGE_INTERVAL - MIN_RULE_CHANGE_INTERVAL) * time_factor
        self._current_rule_interval = BASE_RULE_CHANGE_INTERVAL - interval_reduction
    
    def get_current_rule_interval(self):
        """获取当前规则变化间隔"""
        return self._current_rule_interval
    
    def trigger_interference(self):
        """触发干扰（暂时混淆规则显示）"""
        self._interference_active = True
        self._interference_start_time = time.time()
        self._last_interference_time = time.time()
        
        # 生成一个临时的混淆映射
        shuffled_keys = KEYS.copy()
        random.shuffle(shuffled_keys)
        self._temp_interference_mapping = dict(zip(SYMBOLS, shuffled_keys))
    
    def is_interference_active(self):
        """检查干扰是否激活"""
        if self._interference_active:
            current_time = time.time()
            if current_time - self._interference_start_time >= 2.0:  # 干扰持续2秒
                self._interference_active = False
        return self._interference_active
    
    def get_interference_mapping(self):
        """获取干扰映射"""
        if self._interference_active:
            return self._temp_interference_mapping
        return None
    
    def get_time_since_last_interference(self):
        """获取距离上次干扰的时间"""
        return time.time() - self._last_interference_time
