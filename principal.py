import flet as ft
from typing import Optional
import basedatos as bd
import autenticacion
from bot import Bot

class AplicacionChat:
    
    def __init__(self, pagina: ft.Page):
        self.pagina = pagina
        self.usuario_actual: Optional[dict] = None
        self.bot: Optional[Bot] = None
        
        self.pagina.title = "Chatbot Multi-Usuario"
        self.pagina.theme_mode = ft.ThemeMode.LIGHT
        self.pagina.padding = 0
        self.pagina.window_width = 800
        self.pagina.window_height = 600
        self.pagina.window_resizable = True
        
        try:
            bd.inicializar_basedatos()
            autenticacion.crear_usuario_predeterminado()
        except Exception as e:
            print(f"Error al inicializar base de datos: {e}")
        
        self.mostrar_pantalla_login()
    
    def mostrar_pantalla_login(self):
        self.pagina.controls.clear()
        
        self.campo_usuario = ft.TextField(
            label="Usuario",
            width=300,
            autofocus=True,
            on_submit=lambda _: self.iniciar_sesion()
        )
        
        self.campo_contrasena = ft.TextField(
            label="Contraseña",
            width=300,
            password=True,
            can_reveal_password=True,
            on_submit=lambda _: self.iniciar_sesion()
        )
        
        self.mensaje_login = ft.Text("", color=ft.Colors.RED, size=14)
        
        contenedor_login = ft.Container(
            content=ft.Column(
                [
                    ft.Container(height=50),
                    ft.Icon(ft.Icons.CHAT_BUBBLE_OUTLINE, size=80, color=ft.Colors.BLUE),
                    ft.Container(height=20),
                    ft.Text(
                        "Chatbot Multi-Usuario",
                        size=32,
                        weight=ft.FontWeight.BOLD,
                        text_align=ft.TextAlign.CENTER
                    ),
                    ft.Text(
                        "Inicia sesión para continuar",
                        size=16,
                        color=ft.Colors.GREY_700,
                        text_align=ft.TextAlign.CENTER
                    ),
                    ft.Container(height=30),
                    self.campo_usuario,
                    self.campo_contrasena,
                    self.mensaje_login,
                    ft.Container(height=10),
                    ft.ElevatedButton(
                        "Iniciar Sesión",
                        width=300,
                        on_click=lambda _: self.iniciar_sesion(),
                        style=ft.ButtonStyle(
                            shape=ft.RoundedRectangleBorder(radius=8)
                        )
                    ),
                    ft.Container(height=10),
                    ft.TextButton(
                        "¿No tienes cuenta? Regístrate",
                        on_click=lambda _: self.mostrar_pantalla_registro()
                    ),
                    ft.Container(height=20),
                    ft.Text(
                        "Usuario de prueba: admin / admin123",
                        size=12,
                        color=ft.Colors.GREY_600,
                        italic=True,
                        text_align=ft.TextAlign.CENTER
                    ),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                alignment=ft.MainAxisAlignment.START,
            ),
            expand=True,
            alignment=ft.alignment.center,
        )
        
        self.pagina.add(contenedor_login)
        self.pagina.update()
    
    def mostrar_pantalla_registro(self):
        self.pagina.controls.clear()
        
        self.campo_registro_usuario = ft.TextField(
            label="Usuario (mínimo 3 caracteres)",
            width=300,
            autofocus=True
        )
        
        self.campo_registro_contrasena = ft.TextField(
            label="Contraseña (mínimo 4 caracteres)",
            width=300,
            password=True,
            can_reveal_password=True
        )
        
        self.campo_confirmar_contrasena = ft.TextField(
            label="Confirmar contraseña",
            width=300,
            password=True,
            can_reveal_password=True,
            on_submit=lambda _: self.registrar()
        )
        
        self.mensaje_registro = ft.Text("", size=14)
        
        contenedor_registro = ft.Container(
            content=ft.Column(
                [
                    ft.Container(height=50),
                    ft.Icon(ft.Icons.PERSON_ADD_OUTLINED, size=80, color=ft.Colors.GREEN),
                    ft.Container(height=20),
                    ft.Text(
                        "Crear Nueva Cuenta",
                        size=32,
                        weight=ft.FontWeight.BOLD,
                        text_align=ft.TextAlign.CENTER
                    ),
                    ft.Container(height=30),
                    self.campo_registro_usuario,
                    self.campo_registro_contrasena,
                    self.campo_confirmar_contrasena,
                    self.mensaje_registro,
                    ft.Container(height=10),
                    ft.ElevatedButton(
                        "Registrarse",
                        width=300,
                        on_click=lambda _: self.registrar(),
                        style=ft.ButtonStyle(
                            shape=ft.RoundedRectangleBorder(radius=8)
                        )
                    ),
                    ft.Container(height=10),
                    ft.TextButton(
                        "¿Ya tienes cuenta? Inicia sesión",
                        on_click=lambda _: self.mostrar_pantalla_login()
                    ),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                alignment=ft.MainAxisAlignment.START,
            ),
            expand=True,
            alignment=ft.alignment.center,
        )
        
        self.pagina.add(contenedor_registro)
        self.pagina.update()
    
    def iniciar_sesion(self):
        nombre_usuario = self.campo_usuario.value
        contrasena = self.campo_contrasena.value
        
        exito, mensaje, usuario = autenticacion.iniciar_sesion_usuario(nombre_usuario, contrasena)
        
        if exito:
            self.usuario_actual = usuario
            self.mensaje_login.value = ""
            self.mostrar_pantalla_chat()
        else:
            self.mensaje_login.value = mensaje
            self.mensaje_login.color = ft.Colors.RED
            self.pagina.update()
    
    def registrar(self):
        nombre_usuario = self.campo_registro_usuario.value
        contrasena = self.campo_registro_contrasena.value
        confirmar_contrasena = self.campo_confirmar_contrasena.value
        
        if contrasena != confirmar_contrasena:
            self.mensaje_registro.value = "Las contraseñas no coinciden"
            self.mensaje_registro.color = ft.Colors.RED
            self.pagina.update()
            return
        
        exito, mensaje, id_usuario = autenticacion.registrar_usuario(nombre_usuario, contrasena)
        
        if exito:
            self.mensaje_registro.value = f"{mensaje}. Redirigiendo al login..."
            self.mensaje_registro.color = ft.Colors.GREEN
            self.pagina.update()
            
            import time
            time.sleep(1.5)
            self.mostrar_pantalla_login()
        else:
            self.mensaje_registro.value = mensaje
            self.mensaje_registro.color = ft.Colors.RED
            self.pagina.update()
    
    def mostrar_pantalla_chat(self):
        self.pagina.controls.clear()
        
        try:
            self.bot = Bot()
        except ValueError as e:
            dialogo_error = ft.AlertDialog(
                modal=True,
                title=ft.Text("Error de Configuración"),
                content=ft.Text(str(e)),
                actions=[
                    ft.TextButton("OK", on_click=lambda _: self.pagina.close(dialogo_error))
                ],
            )
            self.pagina.overlay.append(dialogo_error)
            dialogo_error.open = True
            self.pagina.update()
            self.cerrar_sesion()
            return
        
        self.lista_chat = ft.ListView(
            expand=True,
            spacing=10,
            padding=20,
            auto_scroll=True,
        )
        
        self.cargar_historial_chat()
        
        self.campo_mensaje = ft.TextField(
            hint_text="Escribe tu mensaje aquí...",
            expand=True,
            multiline=True,
            max_lines=3,
            shift_enter=True,
            on_submit=lambda _: self.enviar_mensaje()
        )
        
        self.boton_enviar = ft.IconButton(
            icon=ft.Icons.SEND,
            tooltip="Enviar mensaje",
            on_click=lambda _: self.enviar_mensaje()
        )
        
        self.texto_estado = ft.Text("", size=12, italic=True, color=ft.Colors.GREY_600)
        
        barra_superior = ft.Container(
            content=ft.Row(
                [
                    ft.Icon(ft.Icons.ACCOUNT_CIRCLE, size=30),
                    ft.Text(
                        f"Usuario: {self.usuario_actual['nombre_usuario']}",
                        size=18,
                        weight=ft.FontWeight.BOLD
                    ),
                    ft.Container(expand=True),
                    ft.IconButton(
                        icon=ft.Icons.DELETE_OUTLINE,
                        tooltip="Limpiar conversación",
                        on_click=lambda _: self.limpiar_conversacion()
                    ),
                    ft.IconButton(
                        icon=ft.Icons.LOGOUT,
                        tooltip="Cerrar sesión",
                        on_click=lambda _: self.cerrar_sesion()
                    ),
                ],
                alignment=ft.MainAxisAlignment.START,
            ),
            padding=15,
            bgcolor=ft.Colors.BLUE_50,
            border=ft.border.only(bottom=ft.BorderSide(1, ft.Colors.BLUE_200)),
        )
        
        area_entrada = ft.Container(
            content=ft.Column(
                [
                    self.texto_estado,
                    ft.Row(
                        [
                            self.campo_mensaje,
                            self.boton_enviar,
                        ],
                        spacing=10,
                    ),
                ],
                spacing=5,
            ),
            padding=15,
            border=ft.border.only(top=ft.BorderSide(1, ft.Colors.GREY_300)),
        )
        
        diseno_principal = ft.Column(
            [
                barra_superior,
                ft.Container(
                    content=self.lista_chat,
                    expand=True,
                    bgcolor=ft.Colors.GREY_50,
                ),
                area_entrada,
            ],
            spacing=0,
            expand=True,
        )
        
        self.pagina.add(diseno_principal)
        self.pagina.update()
    
    def cargar_historial_chat(self):
        if not self.usuario_actual:
            return
        
        conversaciones = bd.obtener_conversaciones_usuario(self.usuario_actual['id'])
        
        for msj in conversaciones:
            self.agregar_mensaje_interfaz(msj['rol'], msj['contenido'], guardar=False)
    
    def agregar_mensaje_interfaz(self, rol: str, contenido: str, guardar: bool = True):
        es_usuario = rol == 'user'
        
        contenedor_mensaje = ft.Container(
            content=ft.Column(
                [
                    ft.Row(
                        [
                            ft.Icon(
                                ft.Icons.PERSON if es_usuario else ft.Icons.SMART_TOY,
                                size=20,
                                color=ft.Colors.BLUE if es_usuario else ft.Colors.GREEN
                            ),
                            ft.Text(
                                "Tú" if es_usuario else "Asistente",
                                weight=ft.FontWeight.BOLD,
                                size=14,
                            ),
                        ],
                        spacing=5,
                    ),
                    ft.Container(
                        content=ft.Text(contenido, selectable=True),
                        padding=10,
                        bgcolor=ft.Colors.BLUE_100 if es_usuario else ft.Colors.GREEN_100,
                        border_radius=10,
                    ),
                ],
                spacing=5,
            ),
            padding=ft.padding.only(left=10 if es_usuario else 0, right=0 if es_usuario else 10),
        )
        
        self.lista_chat.controls.append(contenedor_mensaje)
        self.pagina.update()
    
    def enviar_mensaje(self):
        mensaje = self.campo_mensaje.value.strip()
        
        if not mensaje:
            return
        
        self.campo_mensaje.value = ""
        self.campo_mensaje.focus()
        
        self.boton_enviar.disabled = True
        self.texto_estado.value = "Enviando mensaje..."
        self.pagina.update()
        
        self.agregar_mensaje_interfaz('user', mensaje, guardar=False)
        
        self.texto_estado.value = "El asistente está escribiendo..."
        self.pagina.update()
        
        try:
            respuesta = self.bot.enviar_mensaje(self.usuario_actual['id'], mensaje)
            self.agregar_mensaje_interfaz('assistant', respuesta, guardar=False)
            self.texto_estado.value = ""
        except Exception as e:
            mensaje_error = f"Error: {str(e)}"
            self.agregar_mensaje_interfaz('assistant', mensaje_error, guardar=False)
            self.texto_estado.value = ""
        
        self.boton_enviar.disabled = False
        self.pagina.update()
    
    def limpiar_conversacion(self):
        def confirmar_limpieza(e):
            if e.control.text == "Sí":
                if self.bot:
                    self.bot.limpiar_historial(self.usuario_actual['id'])
                self.lista_chat.controls.clear()
                self.pagina.update()
            self.pagina.close(dialogo)
        
        dialogo = ft.AlertDialog(
            modal=True,
            title=ft.Text("Confirmar"),
            content=ft.Text("¿Estás seguro de que deseas eliminar toda la conversación?"),
            actions=[
                ft.TextButton("Sí", on_click=confirmar_limpieza),
                ft.TextButton("No", on_click=lambda _: self.pagina.close(dialogo)),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        
        self.pagina.overlay.append(dialogo)
        dialogo.open = True
        self.pagina.update()
    
    def cerrar_sesion(self):
        self.usuario_actual = None
        self.bot = None
        self.mostrar_pantalla_login()

def principal(pagina: ft.Page):
    AplicacionChat(pagina)

if __name__ == "__main__":
    ft.app(target=principal)
