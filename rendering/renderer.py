import arcade


class Renderer:
    """游戏渲染器"""
    
    def __init__(self, width, height, game_manager):
        self.width = width
        self.height = height
        self.game_manager = game_manager
    
    def draw(self):
        """绘制游戏画面"""
        # 绘制玩家
        self._draw_player()
        
        # 绘制子弹
        self._draw_bullets()
        
        # 绘制敌人，使用实际图片
        self._draw_enemies()
        
        # 绘制UI
        self._draw_ui()
    
    def _draw_player(self):
        """绘制玩家，使用实际图片"""
        player = self.game_manager.player
        # 使用实际的玩家图片
        player_sprite = arcade.Sprite("images/player.png", scale=0.2)
        player_sprite.center_x = player.center_x
        player_sprite.center_y = player.center_y
        player_sprite.angle = player.angle
        # 使用arcade.draw_sprite()来绘制Sprite，而不是直接调用sprite.draw()
        arcade.draw_sprite(player_sprite)
    
    def _draw_bullets(self):
        """绘制子弹，使用实际图片"""
        for bullet in self.game_manager.bullets:
            # 使用实际的子弹图片
            bullet_sprite = arcade.Sprite("images/bullet.png", scale=0.2)
            bullet_sprite.center_x = bullet.center_x
            bullet_sprite.center_y = bullet.center_y
            bullet_sprite.angle = bullet.angle
            # 使用arcade.draw_sprite()来绘制Sprite，而不是直接调用sprite.draw()
            arcade.draw_sprite(bullet_sprite)
    
    def _draw_enemies(self):
        """绘制敌人"""
        for enemy in self.game_manager.enemies:
            # 绘制敌人
            r, g, b = enemy.enemy_color
            arcade.draw_circle_filled(
                enemy.center_x, 
                enemy.center_y, 
                enemy.width / 2, 
                (r, g, b)
            )
            
            # 绘制敌人指示点
            margin, dot_radius = 5, 6
            if not (0 <= enemy.center_x <= self.width and 0 <= enemy.center_y <= self.height):
                dx = enemy.center_x - self.game_manager.player.center_x
                dy = enemy.center_y - self.game_manager.player.center_y
                edge_x, edge_y = self._get_edge_point(
                    self.game_manager.player.center_x, 
                    self.game_manager.player.center_y, 
                    dx, dy, 
                    self.width, self.height, 
                    margin
                )
                arcade.draw_circle_filled(edge_x, edge_y, dot_radius, (r, g, b))
    
    def _draw_ui(self):
        """绘制UI"""
        # 显示敌人存活总数量
        arcade.draw_text(
            f"敌人数量: {len(self.game_manager.enemies)}", 
            10, 
            self.height - 30, 
            arcade.color.BLACK, 
            20
        )
        
        # 显示每个敌人到玩家的距离
        if self.game_manager.enemies:
            for i, enemy in enumerate(self.game_manager.enemies):
                # 计算敌人到玩家的距离
                distance = ((enemy.center_x - self.game_manager.player.center_x) ** 2 + 
                           (enemy.center_y - self.game_manager.player.center_y) ** 2) ** 0.5
                # 为每个敌人显示距离，位置依次下移，文本颜色与敌人颜色一致
                y_pos = self.height - 60 - (i * 20)
                r, g, b = enemy.enemy_color
                arcade.draw_text(
                    f"敌人 {i+1}: 距离 {distance:.1f}", 
                    10, 
                    y_pos, 
                    (r, g, b), 
                    16
                )
    
    def _get_edge_point(self, center_x, center_y, dx, dy, width, height, margin):
        """计算从中心点指向屏幕边缘的交点"""
        x0, y0 = center_x, center_y
        t_list = []
        
        # 计算与左右边缘的交点
        if dx != 0:
            # 左边缘
            t = (margin - x0) / dx
            y = y0 + t * dy
            if margin <= y <= height - margin and t > 0:
                t_list.append((t, margin, y))
            
            # 右边缘
            t = (width - margin - x0) / dx
            y = y0 + t * dy
            if margin <= y <= height - margin and t > 0:
                t_list.append((t, width - margin, y))
        
        # 计算与上下边缘的交点
        if dy != 0:
            # 上边缘
            t = (height - margin - y0) / dy
            x = x0 + t * dx
            if margin <= x <= width - margin and t > 0:
                t_list.append((t, x, height - margin))
            
            # 下边缘
            t = (margin - y0) / dy
            x = x0 + t * dx
            if margin <= x <= width - margin and t > 0:
                t_list.append((t, x, margin))
        
        # 返回最近的交点
        if t_list:
            _, edge_x, edge_y = min(t_list, key=lambda item: item[0])
            return edge_x, edge_y
        
        # 如果没有交点，返回中心点
        return center_x, center_y
