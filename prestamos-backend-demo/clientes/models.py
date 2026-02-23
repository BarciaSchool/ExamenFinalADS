from django.db import models



class Fideicomiso(models.Model):
    razon_social = models.CharField("Razón Social", max_length=100, unique=True, blank=True)
    ruc = models.CharField("RUC", max_length=13, blank=True)  
    descripcion = models.TextField(blank=True, null=True)
    fecha_creacion = models.DateField(auto_now_add=True)
    constituyentes = models.ManyToManyField(
        'Clientes',
        related_name='fideicomisos_constituidos',
        blank=True
    )
    ejemplo = models.TextField(default="HOLA")

    beneficiarios = models.ManyToManyField(
        'Clientes',
        related_name='fideicomisos_beneficiarios',
        blank=True
    )

    def __str__(self):
        return self.razon_social


class Identificacion(models.Model):
    id = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=100)
    activo = models.BooleanField(default=True)

    def __str__(self):
        return self.nombre


class Empresa(models.Model):
    ruc = models.CharField(max_length=13, blank=True, null=True)
    razon_social = models.CharField(max_length=150)
    correo = models.EmailField(blank=True, null=True)

    def __str__(self):
        return self.razon_social


class ActividadEconomica(models.Model):
    nombre = models.CharField(max_length=150)
    activo = models.BooleanField(default=True)

    def __str__(self):
        return self.nombre


class Clientes(models.Model):
    identificacion = models.CharField(max_length=20, unique=True)
    fideicomiso = models.ForeignKey(Fideicomiso, on_delete=models.PROTECT, null=True, blank=True, related_name="clientes")
    nombre = models.CharField(max_length=100)
    apellido = models.CharField(max_length=100)
    razon_social = models.CharField(max_length=150, blank=True, null=True)
    correo_electronico = models.EmailField()
    numero_celular = models.CharField(max_length=15)
    direccion = models.CharField(max_length=255, blank=True, null=True)
    tipo_identificacion = models.ForeignKey(Identificacion, on_delete=models.PROTECT, null=True, blank=True)

    empresa = models.ForeignKey(Empresa, on_delete=models.PROTECT, null=True, blank=True)
    actividad_economica = models.ForeignKey(ActividadEconomica, on_delete=models.PROTECT, null=True, blank=True)

    constituyente = models.BooleanField(default=False)
    constituyente_adhente = models.BooleanField(default=False)
    constituyente_beneficiario = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.nombre} {self.apellido} ({self.identificacion})"

