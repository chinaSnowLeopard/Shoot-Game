import arcade
import time
import math
from enemy import Enemy
from utils import velocity_components, get_edge_point


class Game(arcade.Window):
    def __init__(self):
        # 初始化游戏窗口
        super().__init__(1000, 700, "枪击游戏")
        arcade.set_background_color(arcade.color.WHITE)

        # 玩家中心位置
        self.game_center_x, self.game_center_y = 450, 350

        # 初始化玩家
        self.player = arcade.Sprite("images/player.png", scale=0.2)
        self.player.center_x, self.player.center_y = (
            self.game_center_x,
            self.game_center_y,
        )
        # 不设置初始角度，使用图片默认朝向
        self.player.speed = 0
        self.player.max_speed = 100
        self.player.acceleration = 2  # 加速系数
        self.player.deceleration = 5  # 减速系数
        self.player.rotation_speed = 10  # 增加旋转速度（从2调整为10）
        self.player.target_angle = self.player.angle  # 目标角度
        self.player.is_rotating_left = False  # 向左旋转标志
        self.player.is_rotating_right = False  # 向右旋转标志

        # 子弹列表
        self.bullet_list = arcade.SpriteList()

        # 移动方向
        self.move_direction = None

        # 敌人相关
        self.enemies = []  # 敌人列表，最多3个
        self.enemy_last_dead_time = None
        self.enemy_respawn_delay = 2.0

        # 生成第一个敌人
        self.spawn_enemy(first=True)

    def spawn_enemy(self, first=False):
        # 生成敌人，确保一分钟内最多3个敌人
        if len(self.enemies) < 3:
            enemy = Enemy(self.width, self.height, first)
            self.enemies.append(enemy)

    def on_key_press(self, symbol, modifiers):
        # 键盘按下事件处理
        if symbol == arcade.key.LEFT:
            # 向左旋转
            self.player.is_rotating_left = True
        elif symbol == arcade.key.RIGHT:
            # 向右旋转
            self.player.is_rotating_right = True
        elif symbol == arcade.key.UP or symbol == arcade.key.DOWN:
            # 前进或后退
            self.move_direction = symbol
        elif symbol == arcade.key.SPACE:
            # 发射子弹
            bullet = arcade.Sprite("images/bullet.png", scale=0.2)
            bullet.center_x, bullet.center_y = self.game_center_x, self.game_center_y
            bullet.angle = self.player.angle

            # 计算子弹速度分量：玩家图片朝右，0度朝右
            angle_rad = math.radians(-self.player.angle)
            bullet_dx = math.cos(angle_rad) * 10  # 朝右为正
            bullet_dy = math.sin(angle_rad) * 10  # 朝上为正，朝下为负

            bullet.dx, bullet.dy = bullet_dx, bullet_dy
            self.bullet_list.append(bullet)

    def on_key_release(self, symbol, modifiers):
        # 键盘释放事件处理
        if symbol == arcade.key.LEFT:
            # 停止向左旋转
            self.player.is_rotating_left = False
        elif symbol == arcade.key.RIGHT:
            # 停止向右旋转
            self.player.is_rotating_right = False
        elif symbol == self.move_direction:
            # 停止移动 - 开始减速
            self.move_direction = None

    def on_update(self, delta_time):
        # 更新游戏状态
        self.player.center_x, self.player.center_y = (
            self.game_center_x,
            self.game_center_y,
        )

        move_vx = move_vy = player_accel_x = player_accel_y = 0

        # 1. 平滑旋转
        # 根据旋转标志调整旋转速度（修复左右方向搞反问题）
        if self.player.is_rotating_left:
            self.player.angle -= (
                self.player.rotation_speed * delta_time * 60
            )  # 每秒旋转速度（向左转）
        elif self.player.is_rotating_right:
            self.player.angle += (
                self.player.rotation_speed * delta_time * 60
            )  # 每秒旋转速度（向右转）

        # 2. 平滑移动
        if self.move_direction:
            # 加速效果
            accel = self.player.acceleration * delta_time * 60  # 每秒加速度
            if self.player.speed < self.player.max_speed:
                self.player.speed += accel
                # 限制最大速度
                if self.player.speed > self.player.max_speed:
                    self.player.speed = self.player.max_speed
        else:
            # 急减速效果
            if self.player.speed > 0:
                decel = self.player.deceleration * delta_time * 60  # 每秒减速度
                self.player.speed -= decel
                # 防止速度为负
                if self.player.speed < 0:
                    self.player.speed = 0

        # 3. 计算移动向量
        if self.player.speed > 0:
            # 反转符号：上键前进，下键后退
            sign = (
                -1
                if self.move_direction == arcade.key.UP
                else 1 if self.move_direction == arcade.key.DOWN else 0
            )

            # 直接根据玩家朝向计算前进方向
            # 玩家图片朝右，所以前进方向由旋转角度决定
            # 使用顺时针旋转，0度朝右
            angle_rad = math.radians(-self.player.angle)
            forward_x = math.cos(angle_rad)  # 朝右为正
            forward_y = math.sin(angle_rad)  # 朝上为正，朝下为负

            # 计算移动向量
            move_vx = sign * forward_x * self.player.speed
            move_vy = sign * forward_y * self.player.speed
            player_accel_x, player_accel_y = move_vx, move_vy

        # 更新子弹位置
        for bullet in list(self.bullet_list):
            bullet.center_x += bullet.dx + move_vx
            bullet.center_y += bullet.dy + move_vy

            # 移除超出屏幕的子弹
            if not (
                0 <= bullet.center_x <= self.width
                and 0 <= bullet.center_y <= self.height
            ):
                bullet.remove_from_sprite_lists()

        # 敌人更新
        # 检查是否需要生成新敌人（只有当所有敌人都被消灭后才会生成）
        if not self.enemies:
            if (
                self.enemy_last_dead_time is None
                or time.time() - self.enemy_last_dead_time >= self.enemy_respawn_delay
            ):
                # 生成新的一组敌人（1-3个随机）
                import random

                enemy_count = random.randint(1, 3)  # 随机生成1-3个敌人
                for i in range(enemy_count):
                    self.spawn_enemy(first=i == 0)
                self.enemy_last_dead_time = None

        # 更新所有敌人的状态
        enemies_to_remove = []
        for enemy in self.enemies:
            if enemy.update(
                self.game_center_x,
                self.game_center_y,
                move_vx,
                move_vy,
                player_accel_x,
                player_accel_y,
                self.bullet_list,
            ):
                # 敌人被消灭
                enemies_to_remove.append(enemy)

        # 移除被消灭的敌人
        for enemy in enemies_to_remove:
            self.enemies.remove(enemy)

        # 如果所有敌人都被消灭，记录时间
        if not self.enemies and enemies_to_remove:
            self.enemy_last_dead_time = time.time()

    def on_draw(self):
        # 绘制游戏画面
        self.clear()

        # 绘制玩家
        arcade.draw_sprite(self.player)

        # 绘制子弹
        self.bullet_list.draw()

        # 绘制敌人
        for enemy in self.enemies:
            arcade.draw_sprite(enemy)

            margin, dot_radius = 5, 6

            # 绘制敌人指示点
            if not (
                0 <= enemy.center_x <= self.width and 0 <= enemy.center_y <= self.height
            ):
                dx = enemy.center_x - self.game_center_x
                dy = enemy.center_y - self.game_center_y
                edge_x, edge_y = get_edge_point(
                    self.game_center_x,
                    self.game_center_y,
                    dx,
                    dy,
                    self.width,
                    self.height,
                    margin,
                )
                arcade.draw_circle_filled(edge_x, edge_y, dot_radius, enemy.enemy_color)

        # 显示敌人存活总数量
        arcade.draw_text(
            f"敌人数量: {len(self.enemies)}",
            10,
            self.height - 30,
            arcade.color.BLACK,
            20,
        )

        # 显示每个敌人到玩家的距离
        if self.enemies:
            for i, enemy in enumerate(self.enemies):
                # 计算敌人到玩家的距离
                distance = (
                    (enemy.center_x - self.game_center_x) ** 2
                    + (enemy.center_y - self.game_center_y) ** 2
                ) ** 0.5
                # 为每个敌人显示距离，位置依次下移
                y_pos = self.height - 60 - (i * 20)
                arcade.draw_text(
                    f"敌人 {i+1}: 距离 {distance:.1f}",
                    10,
                    y_pos,
                    enemy.enemy_color,
                    16,
                )


if __name__ == "__main__":
    # 启动游戏
    game = Game()
    arcade.run()
