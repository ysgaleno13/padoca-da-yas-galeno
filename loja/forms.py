"""Formulários públicos da Padoca da Yas Galeno."""

from django import forms
from django.utils import timezone

from loja.models import Pedido


class PedidoForm(forms.ModelForm):
    """Coleta e valida os dados necessários para retirada do pedido."""

    class Meta:
        model = Pedido

        fields = [
            "nome_cliente",
            "telefone",
            "data_retirada",
            "horario_retirada",
            "observacoes",
        ]

        labels = {
            "nome_cliente": "Nome",
            "telefone": "Telefone",
            "data_retirada": "Data de retirada",
            "horario_retirada": "Horário de retirada",
            "observacoes": "Observações",
        }

        widgets = {
            "nome_cliente": forms.TextInput(
                attrs={
                    "placeholder": "Seu nome",
                    "autocomplete": "name",
                }
            ),
            "telefone": forms.TextInput(
                attrs={
                    "placeholder": "(61) 99999-9999",
                    "autocomplete": "tel",
                    "inputmode": "tel",
                }
            ),
            "data_retirada": forms.DateInput(
                attrs={
                    "type": "date",
                }
            ),
            "horario_retirada": forms.TimeInput(
                attrs={
                    "type": "time",
                }
            ),
            "observacoes": forms.Textarea(
                attrs={
                    "placeholder": (
                        "Ex.: embalar separadamente, "
                        "observações sobre a retirada..."
                    ),
                    "rows": 4,
                }
            ),
        }

    def clean_nome_cliente(self):
        """Remove espaços extras e valida o nome informado."""

        nome = self.cleaned_data["nome_cliente"].strip()

        if len(nome) < 2:
            raise forms.ValidationError(
                "Informe o nome do cliente."
            )

        return nome

    def clean_telefone(self):
        """Valida telefone brasileiro com DDD."""

        telefone = self.cleaned_data["telefone"].strip()

        digitos = "".join(
            caractere
            for caractere in telefone
            if caractere.isdigit()
        )

        if len(digitos) < 10 or len(digitos) > 11:
            raise forms.ValidationError(
                "Informe um telefone com DDD válido."
            )

        return telefone

    def clean_data_retirada(self):
        """Impede retirada em uma data passada."""

        data_retirada = self.cleaned_data["data_retirada"]
        hoje = timezone.localdate()

        if data_retirada < hoje:
            raise forms.ValidationError(
                "Escolha uma data de retirada de hoje em diante."
            )

        return data_retirada

    def clean(self):
        """Impede horário passado quando a retirada ocorrer hoje."""

        cleaned_data = super().clean()

        data_retirada = cleaned_data.get("data_retirada")
        horario_retirada = cleaned_data.get("horario_retirada")

        if not data_retirada or not horario_retirada:
            return cleaned_data

        hoje = timezone.localdate()

        if data_retirada == hoje:
            agora = timezone.localtime()

            horario_limite = agora.time().replace(
                second=0,
                microsecond=0,
            )

            if horario_retirada <= horario_limite:
                self.add_error(
                    "horario_retirada",
                    (
                        "Para retirada hoje, escolha um horário "
                        "posterior ao horário atual."
                    ),
                )

        return cleaned_data


class ConsultaPedidoForm(forms.Form):
    """Coleta e normaliza o código usado na consulta pública."""

    codigo = forms.CharField(
        label="Código do pedido",
        max_length=12,
        widget=forms.TextInput(
            attrs={
                "placeholder": "PDC-XXXXXXXX",
                "autocomplete": "off",
                "autocapitalize": "characters",
            }
        ),
    )

    def clean_codigo(self):
        """Normaliza o código para letras maiúsculas."""

        codigo = self.cleaned_data["codigo"]

        return codigo.strip().upper()