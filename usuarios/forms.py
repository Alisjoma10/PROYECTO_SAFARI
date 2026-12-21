from django import forms
from django.contrib.auth.forms import BaseUserCreationForm, UserChangeForm
from usuarios.models import Usuario, Rol, UsuarioRol


class FormularioCreacionUsuario(BaseUserCreationForm):
    class Meta:
        model = Usuario
        fields = ('correo', 'nombre')



class FormularioModificacionUsuario(UserChangeForm):
    roles = forms.ModelMultipleChoiceField(
        queryset=Rol.objects.filter(nombre__in=["ADMINISTRADOR", "CAJERO", "MESERO"]),
        required=False,
        widget=forms.CheckboxSelectMultiple,
        label='Roles del POS'
    )

    class Meta:
        model = Usuario
        fields = '__all__'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        if self.instance.pk:
            self.fields['roles'].initial = UsuarioRol.objects.filter(
                usuario=self.instance
            ).values_list('rol_id', flat=True)

    def clean_roles(self):
        roles = self.cleaned_data['roles']
        if len(roles) > 1:
            raise forms.ValidationError('Solo se permite un rol por usuario.')
        return roles
