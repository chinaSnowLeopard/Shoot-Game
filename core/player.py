import math


class Player:
    """玩家核心逻辑"""
    
    def __init__(self):
        self.center_x, self.center_y = 450, 350
        self.angle = 0  # 初始角度
        self.speed = 0
        self.max_speed = 100
        self.acceleration = 2
        self.deceleration = 5
        self.rotation_speed = 10
        self.is_rotating_left = False
        self.is_rotating_right = False
        self.move_direction = None
    
    def update(self, delta_time):
        """更新玩家状态"""
        # 平滑旋转
        if self.is_rotating_left:
            self.angle -= self.rotation_speed * delta_time * 60
        elif self.is_rotating_right:
            self.angle += self.rotation_speed * delta_time * 60
        
        # 平滑移动
        if self.move_direction:
            # 加速效果
            accel = self.acceleration * delta_time * 60
            if self.speed < self.max_speed:
                self.speed += accel
                if self.speed > self.max_speed:
                    self.speed = self.max_speed
        else:
            # 急减速效果
            if self.speed > 0:
                decel = self.deceleration * delta_time * 60
                self.speed -= decel
                if self.speed < 0:
                    self.speed = 0
    
    def get_forward_vector(self):
        """获取前进方向向量"""
        angle_rad = math.radians(-self.angle)
        forward_x = math.cos(angle_rad)
        forward_y = math.sin(angle_rad)
        return forward_x, forward_y
    
    def get_move_vector(self):
        """获取移动向量"""
        if self.speed <= 0:
            return 0, 0
        
        forward_x, forward_y = self.get_forward_vector()
        sign = -1 if self.move_direction == 'up' else 1 if self.move_direction == 'down' else 0
        return sign * forward_x * self.speed, sign * forward_y * self.speed
