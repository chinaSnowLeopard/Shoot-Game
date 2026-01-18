import random
import math


class Enemy:
    """敌人核心逻辑"""
    
    def __init__(self, width, height, first=False):
        # 敌人颜色和生命值配置
        color_hp = [(255, 0, 0), (0, 0, 255), (0, 255, 0)]  # 红, 蓝, 绿
        
        if first:
            # 第一个敌人固定为红色，1点生命值
            self.enemy_color, self.hp = color_hp[0], 1
        else:
            # 随机选择敌人颜色和生命值
            idx = random.randint(0, 2)
            self.enemy_color = color_hp[idx]
            self.hp = idx + 1
        
        # 敌人属性
        self.radius = 40
        self.width = self.height = self.radius
        self.min_radius = 10
        
        # 根据敌人颜色设置不同的速度
        if self.hp == 1:  # 红色敌人：1点生命值，最慢
            self.max_speed = 3
        elif self.hp == 2:  # 蓝色敌人：2点生命值，中等速度
            self.max_speed = 5
        else:  # 绿色敌人：3点生命值，最快
            self.max_speed = 7
        
        # 从屏幕边缘随机生成敌人
        margin = 10
        side = random.choice(['left', 'right', 'top', 'bottom'])
        
        if side == 'left':
            self.center_x = -margin
            self.center_y = random.uniform(margin, height - margin)
        elif side == 'right':
            self.center_x = width + margin
            self.center_y = random.uniform(margin, height - margin)
        elif side == 'top':
            self.center_y = height + margin
            self.center_x = random.uniform(margin, width - margin)
        else:
            self.center_y = -margin
            self.center_x = random.uniform(margin, width - margin)
        
        # 初始速度为0
        self.speed_x = self.speed_y = 0
    
    def update(self, target_x, target_y, move_vx, move_vy, player_accel_x, player_accel_y):
        """更新敌人状态"""
        # 计算敌人到目标的方向
        dx, dy = target_x - self.center_x, target_y - self.center_y
        distance = math.hypot(dx, dy)
        
        # 计算加速度
        accel_x = 0.2 * dx / distance if distance > 1 else 0
        accel_y = 0.2 * dy / distance if distance > 1 else 0
        
        # 受玩家加速度影响
        accel_x += -player_accel_x * 0.05
        accel_y += -player_accel_y * 0.05
        
        # 更新速度
        self.speed_x += accel_x
        self.speed_y += accel_y
        
        # 限制最大速度
        speed = math.hypot(self.speed_x, self.speed_y)
        if speed > self.max_speed:
            scale = self.max_speed / speed
            self.speed_x *= scale
            self.speed_y *= scale
        
        # 更新位置
        self.center_x += self.speed_x + move_vx
        self.center_y += self.speed_y + move_vy
    
    def check_collision(self, bullet):
        """检查敌人与子弹的碰撞"""
        dx = bullet.center_x - self.center_x
        dy = bullet.center_y - self.center_y
        distance = math.hypot(dx, dy)
        return distance < (self.width / 2 + bullet.width / 2)
    
    def take_damage(self, damage=1):
        """敌人受到伤害"""
        self.hp -= damage
        
        # 蓝球和绿球被击中后变小
        if self.hp > 0 and self.hp in [2, 3]:
            new_radius = max(self.width - 10, self.min_radius)
            self.width = self.height = new_radius
        
        return self.hp <= 0
