from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from usuarios.models import Usuario, Rol, Trabajador, UsuarioRol
from usuarios.forms import FormularioCreacionUsuario, FormularioModificacionUsuario



class UsuarioAdmin(UserAdmin):
    add_form = FormularioCreacionUsuario
    form = FormularioModificacionUsuario
    model = Usuario

    list_display = ('correo', 'nombre', 'is_active', 'is_staff')
    list_filter = ('is_active', 'is_staff')
    search_fields = ('correo', 'nombre')
    ordering = ('nombre',)


    fieldsets = (
        ('Datos del usuario', {
            'fields': ('correo', 'nombre', 'password')
        }),
        ('Permisos', {
            'fields': ('is_active', 'is_staff', 'is_superuser')
        }),
        ('Roles del POS', {
            'fields': ('roles',)
        }),
    )

    add_fieldsets = (
        ('Nuevo usuario', {
            'fields': ('correo', 'nombre', 'password1', 'password2')
        }),
    )

    filter_horizontal = ()
    def save_related(self, request, form, formsets, change):
        super().save_related(request, form, formsets, change)

        if 'roles' in form.cleaned_data:
            usuario = form.instance
            roles = form.cleaned_data['roles']

            UsuarioRol.objects.filter(
                usuario=usuario
            ).exclude(rol__in=roles).delete()

            for rol in roles:
                UsuarioRol.objects.get_or_create(
                    usuario=usuario,
                    rol=rol
                )

admin.site.register(Usuario, UsuarioAdmin)
admin.site.register(Rol)
admin.site.register(Trabajador)
