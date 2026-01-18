import math


class Bullet:
    """子弹核心逻辑"""
    
    def __init__(self, center_x, center_y, angle, speed=10):
        self.center_x = center_x
        self.center_y = center_y
        self.angle = angle
        self.speed = speed
        
        # 计算子弹速度分量
        angle_rad = math.radians(-self.angle)
        self.dx = math.cos(angle_rad) * self.speed
        self.dy = math.sin(angle_rad) * self.speed
        
        # 子弹属性
        self.width = self.height = 10
        
        # 保存上一帧的位置，用于连续碰撞检测
        self.prev_center_x = center_x
        self.prev_center_y = center_y
    
    def update(self, move_vx, move_vy):
        """更新子弹位置"""
        self.prev_center_x = self.center_x
        self.prev_center_y = self.center_y
        self.center_x += self.dx + move_vx
        self.center_y += self.dy + move_vy
    
    def is_out_of_bounds(self, width, height):
        """检查子弹是否超出屏幕边界"""
        return not (0 <= self.center_x <= width and 0 <= self.center_y <= height)
    
    def check_line_collision(self, enemy):
        """检查子弹的移动轨迹是否与敌人碰撞（连续碰撞检测）"""
        # 使用点到线段的距离公式
        # 线段：从 (prev_center_x, prev_center_y) 到 (center_x, center_y)
        # 点：敌人中心 (enemy.center_x, enemy.center_y)
        
        x1, y1 = self.prev_center_x, self.prev_center_y
        x2, y2 = self.center_x, self.center_y
        x0, y0 = enemy.center_x, enemy.center_y
        
        # 计算线段长度
        line_length = math.hypot(x2 - x1, y2 - y1)
        
        if line_length == 0:
            # 如果线段长度为0（子弹没有移动），使用简单的距离检测
            dx = x0 - x1
            dy = y0 - y1
            distance = math.hypot(dx, dy)
            return distance < (enemy.width / 2 + self.width / 2)
        
        # 计算点到线段的距离
        # 使用投影法：计算点在线段上的投影点
        t = ((x0 - x1) * (x2 - x1) + (y0 - y1) * (y2 - y1)) / (line_length ** 2)
        
        # 限制t在[0, 1]范围内，确保投影点在线段上
        t = max(0, min(1, t))
        
        # 计算投影点坐标
        proj_x = x1 + t * (x2 - x1)
        proj_y = y1 + t * (y2 - y1)
        
        # 计算点到投影点的距离
        distance = math.hypot(x0 - proj_x, y0 - proj_y)
        
        # 检查是否碰撞
        collision_distance = enemy.width / 2 + self.width / 2
        return distance < collision_distance
