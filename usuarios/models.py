from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from usuarios.managers import UsuarioManager
from usuarios.validar_rut import validar_rut
from django.core.exceptions import ValidationError



class Usuario(AbstractBaseUser, PermissionsMixin):
    id_usuario = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=150)
    correo = models.EmailField(unique=True)
    password = models.CharField(max_length=128, db_column='contrasena_hash')
    is_active = models.BooleanField(default=True, db_column='estado')
    is_staff = models.BooleanField(default=False)

    USERNAME_FIELD = 'correo'
    EMAIL_FIELD = 'correo'
    REQUIRED_FIELDS = ['nombre']

    objects = UsuarioManager()

    class Meta:
        db_table = 'usuario'

    def __str__(self):
        return self.nombre


#--------------------------------

class Rol(models.Model):
    id_rol = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=100, unique=True)
    descripcion = models.CharField(max_length=255)

    class Meta:
        db_table = 'rol'

    def __str__(self):
        return self.nombre

    #----------------------------

class UsuarioRol(models.Model):
    pk = models.CompositePrimaryKey('usuario_id', 'rol_id')

    usuario = models.ForeignKey(
        Usuario,
        on_delete=models.PROTECT,
        db_column='id_usuario'
    )

    rol = models.ForeignKey(
        Rol,
        on_delete=models.PROTECT,
        db_column='id_rol'
    )

    class Meta:
        db_table = 'usuario_rol'
        constraints = [
            models.UniqueConstraint(
                fields=['usuario'],
                name='uq_usuario_rol_unico'
            )
        ]

    def __str__(self):
        return f'{self.usuario.nombre} - {self.rol.nombre}'

#---------------------------------------------------------


class Trabajador(models.Model):
    id_trabajador = models.AutoField(primary_key=True)

    usuario = models.OneToOneField(
        Usuario,
        on_delete=models.PROTECT,
        db_column='id_usuario',
        null=True,
        blank=True
    )

    identificacion = models.CharField(max_length=12, unique=True)
    nombre = models.CharField(max_length=150)
    estado = models.BooleanField(default=True)

    def clean(self):
        super().clean()

        try:
            self.identificacion = validar_rut(self.identificacion)

        except ValidationError as error:
            raise ValidationError({'identificacion': error.messages})

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    class Meta:
        db_table = 'trabajador'

    def __str__(self):
        return self.nombre



