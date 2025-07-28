import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import io
import base64
from matplotlib.animation import FuncAnimation
import matplotlib.animation as animation
import imageio

def interpolate_states(initial_state, final_state, steps=30):
    """Интерполирует между двумя квантовыми состояниями."""
    # Получаем углы для начального и конечного состояний
    theta1 = 2 * np.arccos(np.abs(initial_state[0]))
    phi1 = np.angle(initial_state[1]) - np.angle(initial_state[0])

    theta2 = 2 * np.arccos(np.abs(final_state[0]))
    phi2 = np.angle(final_state[1]) - np.angle(final_state[0])

    # Создаем промежуточные состояния
    thetas = np.linspace(theta1, theta2, steps)
    phis = np.linspace(phi1, phi2, steps)

    return thetas, phis

def create_bloch_animation(initial_state, final_state, duration=2000):
    """Создает анимированную визуализацию перехода между состояниями на сфере Блоха."""
    # Получаем углы для состояний
    theta1 = 2 * np.arccos(np.abs(initial_state[0]))
    phi1 = np.angle(initial_state[1]) - np.angle(initial_state[0])

    theta2 = 2 * np.arccos(np.abs(final_state[0]))
    phi2 = np.angle(final_state[1]) - np.angle(final_state[0])

    # Создаем набор кадров
    frames = []
    steps = 30

    thetas = np.linspace(theta1, theta2, steps)
    phis = np.linspace(phi1, phi2, steps)

    for theta, phi in zip(thetas, phis):
        # Создаем новый кадр
        fig = plt.figure(figsize=(8, 8))
        ax = fig.add_subplot(111, projection='3d')

        # Рисуем сферу
        u = np.linspace(0, 2 * np.pi, 100)
        v = np.linspace(0, np.pi, 100)
        x_sphere = np.outer(np.cos(u), np.sin(v))
        y_sphere = np.outer(np.sin(u), np.sin(v))
        z_sphere = np.outer(np.ones(np.size(u)), np.cos(v))

        # Рисуем прозрачную сферу
        ax.plot_surface(x_sphere, y_sphere, z_sphere, alpha=0.1, color='b')

        # Рисуем оси
        ax.quiver(0, 0, 0, 1, 0, 0, color='r', alpha=0.5, length=1.3)
        ax.quiver(0, 0, 0, 0, 1, 0, color='g', alpha=0.5, length=1.3)
        ax.quiver(0, 0, 0, 0, 0, 1, color='b', alpha=0.5, length=1.3)

        # Подписи осей
        ax.text(1.5, 0, 0, "|+⟩", color='r')
        ax.text(0, 1.5, 0, "|i⟩", color='g')
        ax.text(0, 0, 1.5, "|0⟩", color='b')

        # Вычисляем текущее положение вектора состояния
        x = np.sin(theta) * np.cos(phi)
        y = np.sin(theta) * np.sin(phi)
        z = np.cos(theta)

        # Рисуем вектор состояния
        ax.quiver(0, 0, 0, x, y, z, color='purple', length=1)

        # Настройка отображения
        ax.set_xlabel('X')
        ax.set_ylabel('Y')
        ax.set_zlabel('Z')
        ax.set_title('Анимация перехода состояния на сфере Блоха')
        ax.set_box_aspect([1,1,1])

        # Сохраняем кадр
        buf = io.BytesIO()
        plt.savefig(buf, format='png', bbox_inches='tight')
        plt.close()
        frames.append(buf.getvalue())

    # Создаем анимированный GIF из кадров
    final_buf = io.BytesIO()
    imageio.mimsave(final_buf, frames, format='gif', duration=duration/steps)
    return base64.b64encode(final_buf.getvalue()).decode()

def plot_bloch_state(state):
    """Создает визуализацию состояния кубита на сфере Блоха."""
    fig = plt.figure(figsize=(6, 6))
    ax = fig.add_subplot(111, projection='3d')

    # Вычисляем координаты на сфере Блоха
    theta = 2 * np.arccos(np.abs(state[0]))
    phi = np.angle(state[1]) - np.angle(state[0])

    # Переводим в декартовы координаты
    x = np.sin(theta) * np.cos(phi)
    y = np.sin(theta) * np.sin(phi)
    z = np.cos(theta)

    # Рисуем сферу
    u = np.linspace(0, 2 * np.pi, 100)
    v = np.linspace(0, np.pi, 100)
    x_sphere = np.outer(np.cos(u), np.sin(v))
    y_sphere = np.outer(np.sin(u), np.sin(v))
    z_sphere = np.outer(np.ones(np.size(u)), np.cos(v))

    # Рисуем прозрачную сферу
    ax.plot_surface(x_sphere, y_sphere, z_sphere, alpha=0.1, color='b')

    # Рисуем основные оси
    ax.quiver(0, 0, 0, 1, 0, 0, color='r', alpha=0.5, length=1.3)
    ax.quiver(0, 0, 0, 0, 1, 0, color='g', alpha=0.5, length=1.3)
    ax.quiver(0, 0, 0, 0, 0, 1, color='b', alpha=0.5, length=1.3)

    # Подписи осей
    ax.text(1.5, 0, 0, "|+⟩", color='r')
    ax.text(0, 1.5, 0, "|i⟩", color='g')
    ax.text(0, 0, 1.5, "|0⟩", color='b')

    # Рисуем вектор состояния
    ax.quiver(0, 0, 0, x, y, z, color='purple', length=1)

    # Настройка отображения
    ax.set_xlabel('X')
    ax.set_ylabel('Y')
    ax.set_zlabel('Z')
    ax.set_title('Состояние кубита на сфере Блоха')

    # Устанавливаем одинаковый масштаб по всем осям
    ax.set_box_aspect([1,1,1])

    # Преобразуем график в изображение
    buf = io.BytesIO()
    plt.savefig(buf, format='png', bbox_inches='tight')
    plt.close()

    return base64.b64encode(buf.getvalue()).decode()

def plot_state_amplitudes(state):
    """Создает визуализацию амплитуд состояния кубита."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4))

    # Действительная часть
    real_bars = ax1.bar(['|0⟩', '|1⟩'], state.real)
    ax1.set_title('Действительная часть')
    ax1.set_ylim(-1, 1)

    # Добавляем значения над столбцами
    for rect in real_bars:
        height = rect.get_height()
        ax1.text(rect.get_x() + rect.get_width()/2., height,
                f'{height:.3f}', ha='center', va='bottom')

    # Мнимая часть
    imag_bars = ax2.bar(['|0⟩', '|1⟩'], state.imag)
    ax2.set_title('Мнимая часть')
    ax2.set_ylim(-1, 1)

    # Добавляем значения над столбцами
    for rect in imag_bars:
        height = rect.get_height()
        ax2.text(rect.get_x() + rect.get_width()/2., height,
                f'{height:.3f}', ha='center', va='bottom')

    plt.tight_layout()

    # Преобразуем график в изображение
    buf = io.BytesIO()
    plt.savefig(buf, format='png', bbox_inches='tight')
    plt.close()

    return base64.b64encode(buf.getvalue()).decode()