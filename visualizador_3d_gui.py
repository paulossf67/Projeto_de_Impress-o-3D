"""
Visualizador 3D para GUI - Integração com CustomTkinter

Preview 3D interativo de modelos STL na interface gráfica.
"""

import customtkinter as ctk
from PIL import Image, ImageDraw
import numpy as np
from pathlib import Path
from visualizador_3d import Visualizador3D


class Visualizador3DGUI(ctk.CTkFrame):
    """Frame com visualizador 3D para GUI."""

    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)

        self.visualizador = None
        self.imagem_pil = None
        self.angulo_x = 0
        self.angulo_y = 0
        self.zoom = 1.0

        # Layout
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # Barra de ferramentas
        self.criar_toolbar()

        # Canvas para imagem
        self.canvas = ctk.CTkCanvas(self, bg="#2a2a2a", highlightthickness=0)
        self.canvas.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)
        self.canvas.bind("<Button-1>", self.on_canvas_press)
        self.canvas.bind("<B1-Motion>", self.on_canvas_drag)
        self.canvas.bind("<MouseWheel>", self.on_canvas_wheel)
        self.canvas.bind("<Button-4>", self.on_canvas_wheel)
        self.canvas.bind("<Button-5>", self.on_canvas_wheel)

        self.ultima_pos = None

        # Info
        self.info_label = ctk.CTkLabel(self, text="Nenhum modelo carregado", text_color="gray")
        self.info_label.grid(row=2, column=0, sticky="w", padx=10, pady=5)

    def criar_toolbar(self):
        """Cria barra de ferramentas."""
        toolbar = ctk.CTkFrame(self)
        toolbar.grid(row=0, column=0, sticky="ew", padx=10, pady=5)

        btn_load = ctk.CTkButton(
            toolbar,
            text="Carregar STL",
            command=self.carregar_arquivo,
            width=120,
            height=30
        )
        btn_load.pack(side="left", padx=5)

        btn_reset = ctk.CTkButton(
            toolbar,
            text="Reset",
            command=self.resetar_vista,
            width=100,
            height=30
        )
        btn_reset.pack(side="left", padx=5)

        btn_salvar = ctk.CTkButton(
            toolbar,
            text="Salvar Imagem",
            command=self.salvar_screenshot,
            width=120,
            height=30
        )
        btn_salvar.pack(side="left", padx=5)

        self.label_info = ctk.CTkLabel(toolbar, text="", text_color="gray", font=("Arial", 10))
        self.label_info.pack(side="right", padx=5)

    def carregar_arquivo(self):
        """Carrega arquivo STL."""
        from tkinter import filedialog

        arquivo = filedialog.askopenfilename(
            filetypes=[("STL files", "*.stl"), ("OBJ files", "*.obj"), ("PLY files", "*.ply")]
        )

        if arquivo:
            self.visualizador = Visualizador3D(arquivo)

            if self.visualizador.carregada:
                self.atualizar_preview()
                self.atualizar_info()
            else:
                self.info_label.configure(text="Erro ao carregar arquivo")

    def atualizar_preview(self):
        """Atualiza preview 3D."""
        if not self.visualizador or not self.visualizador.carregada:
            return

        # Gera imagem 2D do modelo
        self.imagem_pil = self.gerar_preview_2d()
        self.exibir_preview()

    def gerar_preview_2d(self) -> Image.Image:
        """Gera imagem 2D do modelo 3D."""
        try:
            malha = self.visualizador.malha
            vertices = malha.vertices.copy()

            # Rotação
            rotation_x = np.radians(self.angulo_x)
            rotation_y = np.radians(self.angulo_y)

            rot_x = np.array([
                [1, 0, 0],
                [0, np.cos(rotation_x), -np.sin(rotation_x)],
                [0, np.sin(rotation_x), np.cos(rotation_x)]
            ])

            rot_y = np.array([
                [np.cos(rotation_y), 0, np.sin(rotation_y)],
                [0, 1, 0],
                [-np.sin(rotation_y), 0, np.cos(rotation_y)]
            ])

            vertices = vertices @ rot_x.T @ rot_y.T

            # Normalizar
            min_v = vertices.min(axis=0)
            max_v = vertices.max(axis=0)
            vertices = (vertices - min_v) / (max_v - min_v + 1e-6) * 300

            # Projetar em 2D (isométrica)
            proj_2d = vertices[:, :2] * self.zoom + np.array([400, 300])

            # Criar imagem
            img = Image.new("RGB", (800, 600), color="#2a2a2a")
            draw = ImageDraw.Draw(img)

            # Desenhar faces
            for face in malza.faces:
                pontos = [tuple(proj_2d[i]) for i in face]

                if len(pontos) >= 3:
                    cor = tuple(np.random.randint(100, 150, 3))
                    draw.polygon(pontos, fill=cor, outline=(200, 200, 200))

            return img

        except Exception as e:
            print(f"Erro ao gerar preview: {e}")
            return self.criar_imagem_erro()

    def criar_imagem_erro(self) -> Image.Image:
        """Cria imagem de erro."""
        img = Image.new("RGB", (800, 600), color="#2a2a2a")
        draw = ImageDraw.Draw(img)
        draw.text((300, 280), "Erro ao renderizar", fill=(255, 0, 0))
        return img

    def exibir_preview(self):
        """Exibe preview no canvas."""
        if not self.imagem_pil:
            return

        self.photo_image = ctk.CTkImage(self.imagem_pil, size=(800, 600))
        self.canvas.create_image(400, 300, image=self.photo_image)

    def on_canvas_press(self, event):
        """Pressiona mouse no canvas."""
        self.ultima_pos = (event.x, event.y)

    def on_canvas_drag(self, event):
        """Arrasta mouse no canvas."""
        if not self.ultima_pos:
            return

        dx = event.x - self.ultima_pos[0]
        dy = event.y - self.ultima_pos[1]

        self.angulo_y += dx * 0.5
        self.angulo_x += dy * 0.5

        self.ultima_pos = (event.x, event.y)
        self.atualizar_preview()

    def on_canvas_wheel(self, event):
        """Roda mouse no canvas (zoom)."""
        if event.num == 5 or event.delta < 0:
            self.zoom *= 0.9
        else:
            self.zoom *= 1.1

        self.zoom = max(0.1, min(5.0, self.zoom))
        self.atualizar_preview()

    def resetar_vista(self):
        """Reseta vista."""
        self.angulo_x = 0
        self.angulo_y = 0
        self.zoom = 1.0
        self.atualizar_preview()

    def atualizar_info(self):
        """Atualiza informações do modelo."""
        if not self.visualizador or not self.visualizador.carregada:
            return

        info = self.visualizador.obter_info()
        texto = (
            f"Vertices: {info['vertices']} | Faces: {info['faces']} | "
            f"Volume: {info['volume_mm3']:.0f}mm³ | "
            f"Fechada: {'Sim' if info['é_fechada'] else 'Nao'}"
        )
        self.info_label.configure(text=texto)

    def salvar_screenshot(self):
        """Salva screenshot do preview."""
        if not self.imagem_pil:
            return

        self.imagem_pil.save("preview_3d.png")
        self.label_info.configure(text="Salvo como preview_3d.png")
