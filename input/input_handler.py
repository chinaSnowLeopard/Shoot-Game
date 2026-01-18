import arcade


class InputHandler:
    """输入处理器"""
    
    def __init__(self, game_manager):
        self.game_manager = game_manager
    
    def on_key_press(self, symbol, modifiers):
        """处理键盘按下事件"""
        key_map = {
            arcade.key.LEFT: 'left',
            arcade.key.RIGHT: 'right',
            arcade.key.W: 'up',
            arcade.key.S: 'down',
            arcade.key.SPACE: 'space'
        }
        
        if symbol in key_map:
            self.game_manager.on_key_press(key_map[symbol])
    
    def on_key_release(self, symbol, modifiers):
        """处理键盘释放事件"""
        key_map = {
            arcade.key.LEFT: 'left',
            arcade.key.RIGHT: 'right',
            arcade.key.W: 'up',
            arcade.key.S: 'down'
        }
        
        if symbol in key_map:
            self.game_manager.on_key_release(key_map[symbol])
