import math


def velocity_components(angle_degrees, speed):
    """
    计算速度分量

    参数:
        angle_degrees: 角度（度）
        speed: 速度大小

    返回:
        (vx, vy): 速度分量
    """
    theta_rad = math.radians(angle_degrees)
    return speed * math.cos(theta_rad), speed * math.sin(theta_rad)


def get_edge_point(center_x, center_y, dx, dy, width, height, margin):
    """
    计算从中心点指向屏幕边缘的交点

    参数:
        center_x, center_y: 中心点坐标
        dx, dy: 方向向量
        width, height: 屏幕宽度和高度
        margin: 边缘距离

    返回:
        (edge_x, edge_y): 屏幕边缘上的交点坐标
    """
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
