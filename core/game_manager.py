import time
import random
from core.player import Player
from core.enemy import Enemy
from core.bullet import Bullet


class GameManager:
    """游戏核心管理器"""
    
    def __init__(self, width, height):
        self.width = width
        self.height = height
        
        # 游戏对象
        self.player = Player()
        self.enemies = []
        self.bullets = []
        
        # 游戏状态
        self.enemy_last_dead_time = None
        self.enemy_respawn_delay = 2.0
        
        # 生成第一个敌人
        self.spawn_enemy(first=True)
    
    def spawn_enemy(self, first=False):
        """生成敌人"""
        if len(self.enemies) < 3:
            enemy = Enemy(self.width, self.height, first)
            self.enemies.append(enemy)
    
    def spawn_enemies(self):
        """生成一组敌人（1-3个随机）"""
        enemy_count = random.randint(1, 3)
        for i in range(enemy_count):
            self.spawn_enemy(first=i == 0)
    
    def fire_bullet(self):
        """发射子弹"""
        bullet = Bullet(
            self.player.center_x, 
            self.player.center_y, 
            self.player.angle
        )
        self.bullets.append(bullet)
    
    def update(self, delta_time):
        """更新游戏状态"""
        # 更新玩家
        self.player.update(delta_time)
        
        # 获取玩家移动向量
        move_vx, move_vy = self.player.get_move_vector()
        player_accel_x, player_accel_y = move_vx, move_vy
        
        # 更新子弹
        bullets_to_remove = []
        for bullet in self.bullets:
            bullet.update(move_vx, move_vy)
            if bullet.is_out_of_bounds(self.width, self.height):
                bullets_to_remove.append(bullet)
        
        # 移除超出边界的子弹
        for bullet in bullets_to_remove:
            self.bullets.remove(bullet)
        
        # 检查是否需要生成新敌人（只有当所有敌人都被消灭后才会生成）
        if not self.enemies:
            if self.enemy_last_dead_time is None or time.time() - self.enemy_last_dead_time >= self.enemy_respawn_delay:
                # 生成新的一组敌人（1-3个随机）
                self.spawn_enemies()
                self.enemy_last_dead_time = None
        
        # 更新所有敌人的状态
        enemies_to_remove = []
        for enemy in self.enemies:
            enemy.update(
                self.player.center_x, 
                self.player.center_y, 
                move_vx, move_vy, 
                player_accel_x, player_accel_y
            )
            
            # 检测子弹碰撞（使用连续碰撞检测）
            enemy_bullets_to_remove = []
            for bullet in self.bullets:
                if bullet.check_line_collision(enemy):
                    enemy_bullets_to_remove.append(bullet)
            
            # 处理碰撞
            if enemy_bullets_to_remove:
                # 敌人受到伤害
                if enemy.take_damage(len(enemy_bullets_to_remove)):
                    enemies_to_remove.append(enemy)
                
                # 移除击中的子弹
                for bullet in enemy_bullets_to_remove:
                    if bullet in self.bullets:
                        self.bullets.remove(bullet)
        
        # 移除被消灭的敌人
        for enemy in enemies_to_remove:
            self.enemies.remove(enemy)
        
        # 如果所有敌人都被消灭，记录时间
        if not self.enemies and enemies_to_remove:
            self.enemy_last_dead_time = time.time()
    
    # --------------------------
    # 输入处理方法
    # --------------------------
    def on_key_press(self, symbol):
        """处理键盘按下事件"""
        if symbol == 'left':
            self.player.is_rotating_left = True
        elif symbol == 'right':
            self.player.is_rotating_right = True
        elif symbol == 'up' or symbol == 'down':
            self.player.move_direction = symbol
        elif symbol == 'space':
            self.fire_bullet()
    
    def on_key_release(self, symbol):
        """处理键盘释放事件"""
        if symbol == 'left':
            self.player.is_rotating_left = False
        elif symbol == 'right':
            self.player.is_rotating_right = False
        elif symbol in ['up', 'down']:
            if symbol == self.player.move_direction:
                self.player.move_direction = None
