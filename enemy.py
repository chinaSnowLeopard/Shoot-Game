import arcade
import random
import math


class Enemy(arcade.Sprite):
    def __init__(self, width, height, first=False):
        # 敌人颜色和生命值配置
        color_hp = [
            (arcade.color.RED, 1),
            (arcade.color.BLUE, 2),
            (arcade.color.GREEN, 3),
        ]

        if first:
            # 第一个敌人固定为红色，1点生命值
            self.enemy_color, self.hp = color_hp[0]
        else:
            # 随机选择敌人颜色和生命值
            self.enemy_color, self.hp = random.choice(color_hp)

        # 敌人半径和速度配置
        radius = 40
        super().__init__()

        # 创建敌人纹理
        self.texture = arcade.make_circle_texture(radius, self.enemy_color)
        self.width = self.height = radius
        self.min_radius = 10

        # 根据敌人颜色设置不同的速度
        if self.enemy_color == arcade.color.RED:  # 红色敌人：1点生命值，最慢
            self.max_speed = 3
        elif self.enemy_color == arcade.color.BLUE:  # 蓝色敌人：2点生命值，中等速度
            self.max_speed = 5
        else:  # 绿色敌人：3点生命值，最快
            self.max_speed = 7

        # 从屏幕边缘随机生成敌人
        margin = 10
        side = random.choice(["left", "right", "top", "bottom"])

        if side == "left":
            self.center_x = -margin
            self.center_y = random.uniform(margin, height - margin)
        elif side == "right":
            self.center_x = width + margin
            self.center_y = random.uniform(margin, height - margin)
        elif side == "top":
            self.center_y = height + margin
            self.center_x = random.uniform(margin, width - margin)
        else:  # bottom
            self.center_y = -margin
            self.center_x = random.uniform(margin, width - margin)

        # 初始速度为0
        self.speed_x = self.speed_y = 0

    def update(
        self,
        target_x,
        target_y,
        move_vx,
        move_vy,
        player_accel_x,
        player_accel_y,
        bullet_list,
    ):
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

        # 检测子弹碰撞
        hit_list = []
        for bullet in bullet_list:
            if arcade.check_for_collision(self, bullet):
                # 支持像素级碰撞检测（如果Arcade库支持）
                if hasattr(arcade, "check_for_collision_with_pixels"):
                    if arcade.check_for_collision_with_pixels(self, bullet):
                        hit_list.append(bullet)
                else:
                    hit_list.append(bullet)

        if hit_list:
            # 减少生命值
            self.hp -= len(hit_list)

            # 移除击中的子弹
            for bullet in hit_list:
                bullet.remove_from_sprite_lists()

            # 蓝球和绿球被击中后变小
            if self.enemy_color in [arcade.color.BLUE, arcade.color.GREEN]:
                if self.hp > 0:
                    new_radius = max(self.width - 10 * len(hit_list), self.min_radius)
                else:
                    new_radius = self.min_radius

                # 更新敌人大小和纹理
                self.width = self.height = new_radius
                self.texture = arcade.make_circle_texture(
                    int(new_radius), self.enemy_color
                )

            # 检查是否被消灭
            if self.hp <= 0:
                return True

        return False
