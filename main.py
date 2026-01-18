import arcade
from core.game_manager import GameManager
from rendering.renderer import Renderer
from input.input_handler import InputHandler


class GameWindow(arcade.Window):
    """主游戏窗口"""
    
    def __init__(self, width, height, title):
        super().__init__(width, height, title)
        
        # 设置背景颜色
        arcade.set_background_color(arcade.color.WHITE)
        
        # 初始化游戏管理器
        self.game_manager = GameManager(width, height)
        
        # 初始化渲染器
        self.renderer = Renderer(width, height, self.game_manager)
        
        # 初始化输入处理器
        self.input_handler = InputHandler(self.game_manager)
    
    def on_key_press(self, symbol, modifiers):
        """键盘按下事件"""
        self.input_handler.on_key_press(symbol, modifiers)
    
    def on_key_release(self, symbol, modifiers):
        """键盘释放事件"""
        self.input_handler.on_key_release(symbol, modifiers)
    
    def on_update(self, delta_time):
        """更新游戏状态"""
        self.game_manager.update(delta_time)
    
    def on_draw(self):
        """绘制游戏画面"""
        self.clear()
        self.renderer.draw()


def main():
    """游戏主入口"""
    width, height = 1000, 700
    title = "枪击游戏"
    
    # 创建游戏窗口
    window = GameWindow(width, height, title)
    
    # 运行游戏              
    arcade.run()


if __name__ == '__main__':
    main()
