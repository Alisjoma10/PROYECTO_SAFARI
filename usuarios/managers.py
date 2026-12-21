from django.contrib.auth.models import BaseUserManager
from django.contrib.auth.password_validation import validate_password
from django.core.validators import validate_email


class UsuarioManager(BaseUserManager):

    def create_user(self, correo, nombre, password=None, **extra_fields):
        if not correo or not correo.strip():
            raise ValueError('El correo es obligatorio.')

        if not nombre or not nombre.strip():
            raise ValueError('El nombre es obligatorio.')

        if not password:
            raise ValueError('La contraseña es obligatoria.')

        correo = self.normalize_email(correo.strip())
        validate_email(correo)

        extra_fields.setdefault('is_staff', False)
        extra_fields.setdefault('is_superuser', False)

        usuario = self.model(
            correo=correo,
            nombre=nombre.strip(),
            **extra_fields
        )

        validate_password(password, usuario)
        usuario.set_password(password)
        usuario.save(using=self._db)

        return usuario

    def create_superuser(self, correo, nombre, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError('El superusuario debe tener is_staff=True.')

        if extra_fields.get('is_superuser') is not True:
            raise ValueError('El superusuario debe tener is_superuser=True.')

        return self.create_user(correo, nombre, password, **extra_fields)
