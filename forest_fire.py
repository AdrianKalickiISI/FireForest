import PySimpleGUI as sg
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import ListedColormap

EMPTY = 0
TREE = 1
BURNING = 2
BURNT = 3

class ForestFire:
    def __init__(self, height, width, p_tree, p_fire):
        self.height = height
        self.width = width
        self.p_tree = p_tree   
        self.p_fire = p_fire
        self.forest = self._init_forest()

    def _init_forest(self):
        forest = np.random.choice(
            [EMPTY, TREE],
            size=(self.height, self.width),
            p=[1 - self.p_tree, self.p_tree]
        )

        tree_positions = np.argwhere(forest == TREE)
        if len(tree_positions) > 0:
            y, x = tree_positions[np.random.randint(len(tree_positions))]
            forest[y, x] = BURNING

        return forest

    def _has_burning_neighbor(self, y, x):
        H, W = self.forest.shape
        for dy in [-1, 0, 1]:
            for dx in [-1, 0, 1]:
                if dy == 0 and dx == 0:
                    continue
                ny, nx = y + dy, x + dx
                if 0 <= ny < H and 0 <= nx < W:
                    if self.forest[ny, nx] == BURNING:
                        return True
        return False

    def step(self):
        H, W = self.forest.shape
        new_forest = self.forest.copy()

        for y in range(H):
            for x in range(W):
                state = self.forest[y, x]

                if state == TREE:
                    if self._has_burning_neighbor(y, x):
                        if np.random.rand() < self.p_fire:
                            new_forest[y, x] = BURNING

                elif state == BURNING:
                    new_forest[y, x] = BURNT

        self.forest = new_forest

    def run(self, max_steps, pause):
        cmap = ListedColormap(['white', 'green', 'red', 'black'])

        plt.figure(1)
        img = plt.imshow(self.forest, cmap=cmap, vmin=0, vmax=3)
        plt.title("Pożar lasu – krok 0")
        plt.axis('off')

        step = 0
        plt.ion()

        while np.any(self.forest == BURNING) and step < max_steps:
            step += 1
            self.step()
            img.set_data(self.forest)
            plt.title(f"Pożar lasu – krok {step}")
            plt.pause(pause)

        plt.ioff()
        plt.show()

        print(f"Symulacja zakończona po {step} krokach.")

def launch_forest(height, width):
    layout = [
        [sg.Input(visible=False)],
        [sg.Text("Prawd. drzewa [0–1]:", size=(20, 1)), sg.InputText("0.7", size=(10, 1))],
        [sg.Text("Prawd. zapłonu [0–1]:", size=(20, 1)), sg.InputText("0.4", size=(10, 1))],
        [sg.Text("Maks. liczba kroków:", size=(20, 1)), sg.InputText("200", size=(10, 1))],
        [sg.Text("Pauza [s]:", size=(20, 1)), sg.InputText("0.2", size=(10, 1))],
        [sg.Submit("Start"), sg.Button("Zmień rozmiar", key="change_size")]
    ]

    window = sg.Window('Forest Fire – ustawienia', layout)

    while True:
        event, values = window.read()
        if event in (sg.WIN_CLOSED, 'Exit'):
            break

        if event == "change_size":
            window.close()
            size_of_forest()
            return

        if event in ("Start", "Submit"):
            try:
                p_tree = float(values[1])
                p_fire = float(values[2])
                max_steps = int(values[3])
                pause = float(values[4])

                if not (0 <= p_tree <= 1 and 0 <= p_fire <= 1):
                    sg.Popup("Prawdopodobieństwa muszą być w przedziale [0, 1].", keep_on_top=True)
                    continue

                if max_steps < 1:
                    sg.Popup("Maksymalna liczba kroków musi być >= 1.", keep_on_top=True)
                    continue

                if pause <= 0:
                    sg.Popup("Pauza musi być > 0.", keep_on_top=True)
                    continue

                window.hide()
                sim = ForestFire(height, width, p_tree, p_fire)
                sim.run(max_steps, pause)
                window.un_hide()

            except ValueError:
                sg.Popup("Podaj poprawne wartości liczbowe.", keep_on_top=True)

    window.close()


def size_of_forest():
    size_layout = [
        [sg.Input(visible=False)],
        [sg.Text("Rozmiar lasu (co najmniej 2x2)")],
        [sg.Text("Height:", size=(8, 1)), sg.InputText("20", size=(10, 1))],
        [sg.Text("Width:", size=(8, 1)), sg.InputText("30", size=(10, 1))],
        [sg.Submit("OK")]
    ]

    size_window = sg.Window('Forest Fire – rozmiar lasu', size_layout, size=(260, 160))

    while True:
        event, values = size_window.read()
        if event in (sg.WIN_CLOSED, 'Exit'):
            break

        if event in ("OK", "Submit"):
            if values[1].lstrip("-").isdigit() and values[2].lstrip("-").isdigit():
                height = int(values[1])
                width = int(values[2])
                if height >= 2 and width >= 2:
                    size_window.close()
                    launch_forest(height, width)
                    return
                else:
                    sg.Popup("Wysokość i szerokość muszą być >= 2.", keep_on_top=True)
            else:
                sg.Popup("Podaj poprawne liczby całkowite.", keep_on_top=True)

    size_window.close()

if __name__ == "__main__":
    size_of_forest()
