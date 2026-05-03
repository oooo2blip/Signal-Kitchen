import pygame
import sys
from config import WINDOW_WIDTH, WINDOW_HEIGHT, FPS, WINDOW_TITLE, KEYS
from game import Game, GameState
from ui import UIRenderer


def main():
    """游戏主函数"""
    # 初始化pygame
    pygame.init()
    
    # 创建窗口
    window = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption(WINDOW_TITLE)
    
    # 创建时钟（控制帧率）
    clock = pygame.time.Clock()
    
    # 创建游戏实例
    game = Game()
    
    # 创建UI渲染器
    ui_renderer = UIRenderer(window)
    
    # 游戏主循环
    running = True
    while running:
        # 处理事件
        for event in pygame.event.get():
            # 窗口关闭事件
            if event.type == pygame.QUIT:
                running = False
            
            # 键盘按下事件
            elif event.type == pygame.KEYDOWN:
                # 退出游戏
                if event.key == pygame.K_ESCAPE:
                    running = False
                
                # 菜单状态 - 空格键开始游戏
                elif game.get_state() == GameState.MENU:
                    if event.key == pygame.K_SPACE:
                        game.start_game()
                
                # 游戏进行中状态
                elif game.get_state() == GameState.PLAYING:
                    # 暂停游戏
                    if event.key == pygame.K_p:
                        game.toggle_pause()
                    # 处理游戏按键
                    elif event.key in KEYS:
                        game.handle_key_press(event.key)
                
                # 暂停状态
                elif game.get_state() == GameState.PAUSED:
                    # 继续游戏
                    if event.key == pygame.K_p:
                        game.toggle_pause()
                
                # 游戏结束状态
                elif game.get_state() == GameState.GAME_OVER:
                    # 重新开始
                    if event.key == pygame.K_SPACE:
                        game.start_game()
        
        # 更新游戏状态
        game.update()
        
        # 渲染界面
        ui_renderer.render(game)
        
        # 更新显示
        pygame.display.flip()
        
        # 控制帧率
        clock.tick(FPS)
    
    # 退出pygame
    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
