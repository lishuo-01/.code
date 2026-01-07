import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from scipy.integrate import odeint
# 尝试设置中文字体 (Windows常用SimHei，Mac常用Arial Unicode MS)
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS', 'SimSun']
plt.rcParams['axes.unicode_minus'] = False  # 解决负号显示问题

# ===========================
# 1. 系统参数设置 (System Parameters)
# ===========================
m = 1.0       # Mass
k = 20.0      # Stiffness
c = 0.5       # Damping coefficient

omega_n = np.sqrt(k / m)
zeta = c / (2 * np.sqrt(m * k))
print(f"Natural Frequency (ωn): {omega_n:.2f} rad/s")
print(f"Damping Ratio (ζ): {zeta:.3f}")

F0 = 5.0      # Force Amplitude
omega_f = 3.0 # Forcing Frequency

t_end = 15.0
dt = 0.02
t = np.arange(0, t_end, dt)

# ===========================
# 2. 定义运动方程 (Equations of Motion)
# ===========================
def free_vibration_eq(y, t, m, c, k):
    x, v = y
    dydt = [v, -(c/m)*v - (k/m)*x]
    return dydt

def forced_vibration_eq(y, t, m, c, k, F0, omega_f):
    x, v = y
    Force = F0 * np.cos(omega_f * t)
    dydt = [v, (Force - c*v - k*x) / m]
    return dydt

# ===========================
# 3. 求解 (Solving)
# ===========================
# Free Vibration: Initial displacement = 1.0, Initial velocity = 0
y0_free = [1.0, 0.0] 
solution_free = odeint(free_vibration_eq, y0_free, t, args=(m, c, k))
x_free = solution_free[:, 0]

# Forced Vibration: Start from rest
y0_forced = [0.0, 0.0]
solution_forced = odeint(forced_vibration_eq, y0_forced, t, args=(m, c, k, F0, omega_f))
x_forced = solution_forced[:, 0]

# ===========================
# 4. 绘图与动画 (Plotting & Animation)
# ===========================
fig, axes = plt.subplots(2, 2, figsize=(10, 8))
plt.subplots_adjust(hspace=0.4, wspace=0.3)

# --- Left: Free Vibration ---
ax_phys_free = axes[0, 0]
# Title in English
ax_phys_free.set_title("Free Vibration\n(Initial Displacement Release)", fontsize=11, color='blue')
ax_phys_free.set_xlim(-1.5, 1.5)
ax_phys_free.set_ylim(-0.5, 0.5)
ax_phys_free.set_yticks([])
ax_phys_free.set_xticks([])
ax_phys_free.axvline(x=-1.5, color='k', lw=3) 
ax_phys_free.axvline(x=0, color='gray', linestyle='--', alpha=0.5)
mass_free, = ax_phys_free.plot([], [], 's', markersize=20, color='blue', zorder=5)
spring_free, = ax_phys_free.plot([], [], 'b-', lw=2, alpha=0.6)

ax_graph_free = axes[1, 0]
ax_graph_free.set_title("Displacement vs Time", fontsize=10)
ax_graph_free.set_xlim(0, t_end)
ax_graph_free.set_ylim(-1.2, 1.2)
ax_graph_free.set_xlabel("Time (s)")
ax_graph_free.set_ylabel("Displacement x(t)")
ax_graph_free.grid(True, which='both', linestyle='--', alpha=0.5)
line_free, = ax_graph_free.plot([], [], 'b-', lw=2)
point_free, = ax_graph_free.plot([], [], 'bo', markersize=8)

# --- Right: Forced Vibration ---
ax_phys_forced = axes[0, 1]
# Title in English
ax_phys_forced.set_title(f"Forced Vibration\n(Forcing Freq ωf={omega_f})", fontsize=11, color='red')
ax_phys_forced.set_xlim(-1.5, 1.5)
ax_phys_forced.set_ylim(-0.5, 0.5)
ax_phys_forced.set_yticks([])
ax_phys_forced.set_xticks([])
ax_phys_forced.axvline(x=-1.5, color='k', lw=3)
ax_phys_forced.axvline(x=0, color='gray', linestyle='--', alpha=0.5)
mass_forced, = ax_phys_forced.plot([], [], 's', markersize=20, color='red', zorder=5)
spring_forced, = ax_phys_forced.plot([], [], 'r-', lw=2, alpha=0.6)
force_arrow = ax_phys_forced.annotate("", xy=(0,0), xytext=(0,0), arrowprops=dict(arrowstyle="->", color='green', lw=2))

ax_graph_forced = axes[1, 1]
ax_graph_forced.set_title("Displacement vs Time", fontsize=10)
ax_graph_forced.set_xlim(0, t_end)
ax_graph_forced.set_ylim(-1.5, 1.5)
ax_graph_forced.set_xlabel("Time (s)")
ax_graph_forced.set_ylabel("Displacement x(t)")
ax_graph_forced.grid(True, which='both', linestyle='--', alpha=0.5)
line_forced, = ax_graph_forced.plot([], [], 'r-', lw=2)
point_forced, = ax_graph_forced.plot([], [], 'ro', markersize=8)

# ===========================
# 5. Animation Update
# ===========================
def init():
    mass_free.set_data([], [])
    spring_free.set_data([], [])
    line_free.set_data([], [])
    point_free.set_data([], [])
    
    mass_forced.set_data([], [])
    spring_forced.set_data([], [])
    force_arrow.set_visible(False)
    line_forced.set_data([], [])
    point_forced.set_data([], [])
    return mass_free, spring_free, line_free, point_free, mass_forced, spring_forced, force_arrow, line_forced, point_forced

def update(frame):
    current_t = t[frame]
    
    # Free Vib Update
    curr_x_free = x_free[frame]
    mass_free.set_data([curr_x_free], [0])
    spring_free.set_data([-1.5, curr_x_free], [0, 0])
    line_free.set_data(t[:frame+1], x_free[:frame+1])
    point_free.set_data([current_t], [curr_x_free])
    
    # Forced Vib Update
    curr_x_forced = x_forced[frame]
    mass_forced.set_data([curr_x_forced], [0])
    spring_forced.set_data([-1.5, curr_x_forced], [0, 0])
    
    curr_force = F0 * np.cos(omega_f * current_t)
    arrow_len = curr_force * 0.1 
    force_arrow.set_visible(True)
    force_arrow.xy = (curr_x_forced + arrow_len, 0)
    force_arrow.set_position((curr_x_forced, 0))
    
    line_forced.set_data(t[:frame+1], x_forced[:frame+1])
    point_forced.set_data([current_t], [curr_x_forced])
    
    return mass_free, spring_free, line_free, point_free, mass_forced, spring_forced, force_arrow, line_forced, point_forced

ani = animation.FuncAnimation(fig, update, frames=len(t), init_func=init,
                              interval=dt*1000, blit=True, repeat=True)

# === 把原来的 plt.show() 换成下面这两行 ===

# writer='pillow' 表示使用 pillow 库来生成 gif
# fps=50 控制播放速度，数字越大越流畅但文件越大
print("正在渲染并保存 GIF，这可能需要几十秒，请耐心等待...")
ani.save('vibration_animation.gif', writer='pillow', fps=50)

print("保存成功！文件名为 vibration_animation.gif")