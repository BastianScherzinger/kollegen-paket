from django import forms
from .models import Anfrage


class AnfrageForm(forms.ModelForm):
    class Meta:
        model = Anfrage
        fields = ['leistung', 'zusatz_info', 'name', 'email', 'telefon', 'adresse']
        widgets = {
            'zusatz_info': forms.Textarea(attrs={
                'placeholder': 'Beschreiben Sie kurz Ihren Auftrag – z.B. Größe der Immobilie, besondere Gegebenheiten, Wunschtermin ...',
                'rows': 4,
            }),
            'name': forms.TextInput(attrs={'placeholder': 'Vor- und Nachname'}),
            'email': forms.EmailInput(attrs={'placeholder': 'ihre@email.de'}),
            'telefon': forms.TextInput(attrs={'placeholder': '+49 ...'}),
            'adresse': forms.TextInput(attrs={'placeholder': 'Straße, PLZ, Ort des Objekts'}),
        }

    def clean(self):
        cleaned = super().clean()
        name = cleaned.get('name', '').strip()
        email = cleaned.get('email', '').strip()
        if name and len(name) < 2:
            self.add_error('name', 'Bitte geben Sie Ihren vollständigen Namen ein.')
        if email and ('@' not in email or '.' not in email.split('@')[-1]):
            self.add_error('email', 'Bitte geben Sie eine gültige E-Mail-Adresse ein.')
        return cleaned
