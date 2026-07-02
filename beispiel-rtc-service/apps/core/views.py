import html as _html
import json
import logging
import re as _re
import threading
import urllib.request
import urllib.error
from django.shortcuts import render, redirect
from django.http import HttpResponsePermanentRedirect, HttpResponse, JsonResponse
from django.contrib import messages
from django.conf import settings
from django.core.cache import cache
from .forms import AnfrageForm

logger = logging.getLogger('apps.core')


def _is_rate_limited(ip, action, limit=15, window=3600):
    if not ip:
        return False
    key = f'rl:{action}:{ip}'
    count = cache.get(key, 0)
    if count >= limit:
        return True
    cache.set(key, count + 1, timeout=window)
    return False


def _build_html_email(name, leistung, email, telefon, adresse, zusatz_info):
    e = _html.escape
    telefon_str = e(telefon) if telefon else '<span style="color:#666;">&ndash;</span>'
    adresse_str = e(adresse) if adresse else '<span style="color:#666;">&ndash;</span>'

    if zusatz_info:
        zusatz_row = f"""
              <tr>
                <td style="padding:14px 0;">
                  <div style="font-size:11px;color:#888;text-transform:uppercase;letter-spacing:1px;margin-bottom:4px;">Zus&auml;tzliche Informationen</div>
                  <div style="font-size:15px;color:#ddd;white-space:pre-wrap;line-height:1.6;">{e(zusatz_info)}</div>
                </td>
              </tr>"""
        adresse_border = 'border-bottom:1px solid #333;'
    else:
        zusatz_row = ''
        adresse_border = ''

    reply_subject = 'Re: Ihre Anfrage bei RTC-Service'

    return f"""<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
</head>
<body style="margin:0;padding:0;background:#1a1a1a;font-family:Arial,Helvetica,sans-serif;">
  <table width="100%" cellpadding="0" cellspacing="0" style="background:#1a1a1a;padding:32px 16px;">
    <tr><td align="center">
      <table width="600" cellpadding="0" cellspacing="0" style="max-width:600px;width:100%;background:#242424;border-radius:12px;overflow:hidden;">

        <!-- Header -->
        <tr>
          <td style="background:#C00000;padding:28px 36px;text-align:center;">
            <div style="font-size:30px;font-weight:900;color:#fff;letter-spacing:-0.5px;">RTC-Service</div>
          </td>
        </tr>

        <!-- Alert bar -->
        <tr>
          <td style="background:#1a0000;padding:14px 36px;border-left:4px solid #C00000;">
            <span style="color:#C00000;font-weight:bold;font-size:13px;">&#9889; Neue Kundenanfrage eingegangen</span>
          </td>
        </tr>

        <!-- Main -->
        <tr>
          <td style="padding:32px 36px;">
            <p style="margin:0 0 28px;font-size:22px;font-weight:bold;color:#f0f0f0;">
              Anfrage von <span style="color:#C00000;">{e(name)}</span>
            </p>

            <table width="100%" cellpadding="0" cellspacing="0">
              <tr>
                <td style="padding:14px 0;border-bottom:1px solid #333;">
                  <div style="font-size:11px;color:#888;text-transform:uppercase;letter-spacing:1px;margin-bottom:4px;">Leistungsart</div>
                  <div style="font-size:17px;color:#fff;font-weight:bold;">{e(leistung)}</div>
                </td>
              </tr>
              <tr>
                <td style="padding:14px 0;border-bottom:1px solid #333;">
                  <div style="font-size:11px;color:#888;text-transform:uppercase;letter-spacing:1px;margin-bottom:4px;">E-Mail</div>
                  <div style="font-size:16px;">
                    <a href="mailto:{e(email)}" style="color:#C00000;text-decoration:none;font-weight:bold;">{e(email)}</a>
                  </div>
                </td>
              </tr>
              <tr>
                <td style="padding:14px 0;border-bottom:1px solid #333;">
                  <div style="font-size:11px;color:#888;text-transform:uppercase;letter-spacing:1px;margin-bottom:4px;">Telefon</div>
                  <div style="font-size:16px;color:#f0f0f0;">{telefon_str}</div>
                </td>
              </tr>
              <tr>
                <td style="padding:14px 0;{adresse_border}">
                  <div style="font-size:11px;color:#888;text-transform:uppercase;letter-spacing:1px;margin-bottom:4px;">Adresse des Objekts</div>
                  <div style="font-size:16px;color:#f0f0f0;">{adresse_str}</div>
                </td>
              </tr>
              {zusatz_row}
            </table>

            <!-- CTA -->
            <div style="margin-top:32px;text-align:center;">
              <a href="mailto:{e(email)}?subject={reply_subject}"
                 style="display:inline-block;background:#C00000;color:#fff;font-size:16px;font-weight:bold;padding:15px 40px;border-radius:8px;text-decoration:none;">
                &#9993;&nbsp; Jetzt antworten &rarr;
              </a>
            </div>

            <p style="margin:24px 0 0;font-size:12px;color:#666;text-align:center;">
              Antwortzeit-Versprechen: <strong style="color:#C00000;">max. 2 Stunden</strong>
            </p>
          </td>
        </tr>

        <!-- Footer -->
        <tr>
          <td style="background:#111;padding:20px 36px;text-align:center;border-top:1px solid #2a2a2a;">
            <p style="margin:0;font-size:11px;color:#555;">
              Automatisch generiert von
              <a href="https://rtc-service.com" style="color:#777;text-decoration:none;">rtc-service.com</a>
            </p>
            <p style="margin:5px 0 0;font-size:11px;color:#444;">&copy; 2026 RTC-Service &middot; Veilchenstra&szlig;e 22, 68753 Wagh&auml;usel</p>
          </td>
        </tr>

      </table>
    </td></tr>
  </table>
</body>
</html>"""


def _build_customer_anfrage_email(name, leistung):
    e = _html.escape
    return f"""<!DOCTYPE html>
<html lang="de">
<head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head>
<body style="margin:0;padding:0;background:#f4f4f4;font-family:Arial,Helvetica,sans-serif;">
  <table width="100%" cellpadding="0" cellspacing="0" style="background:#f4f4f4;padding:32px 16px;">
    <tr><td align="center">
      <table width="600" cellpadding="0" cellspacing="0" style="max-width:600px;width:100%;background:#ffffff;border-radius:12px;overflow:hidden;box-shadow:0 2px 12px rgba(0,0,0,.08);">
        <tr><td style="background:#C00000;padding:28px 36px;text-align:center;">
          <div style="font-size:28px;font-weight:900;color:#fff;letter-spacing:-.5px;">RTC-Service</div>
          <div style="font-size:12px;color:rgba(255,255,255,.75);margin-top:4px;letter-spacing:2px;text-transform:uppercase;">Technik · Installation · Modernisierung</div>
        </td></tr>
        <tr><td style="padding:36px 36px 24px;">
          <p style="margin:0 0 8px;font-size:22px;font-weight:bold;color:#1a1a1a;">Hallo {e(name)},</p>
          <p style="margin:0 0 24px;font-size:15px;color:#555;line-height:1.7;">
            vielen Dank für Ihre Anfrage! Wir haben alles erhalten und melden uns
            <strong style="color:#C00000;">innerhalb von 2 Stunden</strong> bei Ihnen.
          </p>
          <table width="100%" cellpadding="0" cellspacing="0" style="background:#f9f9f9;border-radius:8px;margin-bottom:28px;">
            <tr><td style="padding:20px 24px;">
              <div style="font-size:11px;color:#999;text-transform:uppercase;letter-spacing:1px;margin-bottom:6px;">Ihre angefragte Leistung</div>
              <div style="font-size:17px;font-weight:bold;color:#1a1a1a;">{e(leistung)}</div>
            </td></tr>
          </table>
          <p style="margin:0 0 24px;font-size:15px;color:#555;line-height:1.7;">
            Falls Sie vorab Fragen haben, erreichen Sie uns direkt:
          </p>
          <table cellpadding="0" cellspacing="0" style="margin-bottom:8px;">
            <tr>
              <td style="padding-right:12px;">
                <a href="tel:+491727528254" style="display:inline-block;background:#C00000;color:#fff;font-size:14px;font-weight:bold;padding:12px 24px;border-radius:8px;text-decoration:none;">&#128222;&nbsp; 0172 7528254</a>
              </td>
              <td>
                <a href="https://wa.me/491727528254" style="display:inline-block;background:#25D366;color:#fff;font-size:14px;font-weight:bold;padding:12px 24px;border-radius:8px;text-decoration:none;">WhatsApp</a>
              </td>
            </tr>
          </table>
        </td></tr>
        <tr><td style="background:#f9f9f9;padding:20px 36px;text-align:center;border-top:1px solid #eee;">
          <p style="margin:0;font-size:11px;color:#aaa;">RTC-Service &middot; Veilchenstra&szlig;e 22, 68753 Wagh&auml;usel &middot; <a href="https://rtc-service.com" style="color:#aaa;">rtc-service.com</a></p>
        </td></tr>
      </table>
    </td></tr>
  </table>
</body></html>"""


def _build_customer_angebot_email(name, leistung_label, groesse_label, pmin, pmax):
    e = _html.escape
    parts = leistung_label.split(' | Tel:')[0] if ' | Tel:' in leistung_label else leistung_label
    services = [s.strip() for s in parts.split(',') if s.strip()]
    service_rows = ''.join(
        f'<tr><td style="padding:10px 0;border-bottom:1px solid #f0f0f0;">'        f'<span style="color:#C00000;font-weight:900;margin-right:10px;">&#10003;</span>'        f'<span style="font-size:14px;color:#333;">{e(s)}</span></td></tr>'
        for s in services
    ) if services else f'<tr><td style="padding:10px 0;font-size:14px;color:#333;">{e(leistung_label)}</td></tr>'
    typ = e(groesse_label) if groesse_label else ''
    typ_row = f'<div style="display:inline-block;background:#fff3f3;border:1px solid #ffcccc;border-radius:20px;padding:4px 14px;font-size:12px;color:#C00000;font-weight:700;margin-bottom:20px;">{typ}</div>' if typ else ''
    return f"""<!DOCTYPE html>
<html lang="de">
<head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head>
<body style="margin:0;padding:0;background:#f0f0f0;font-family:Arial,Helvetica,sans-serif;">
<table width="100%" cellpadding="0" cellspacing="0" style="background:#f0f0f0;padding:32px 16px;">
<tr><td align="center">
<table width="600" cellpadding="0" cellspacing="0" style="max-width:600px;width:100%;background:#fff;border-radius:16px;overflow:hidden;box-shadow:0 4px 24px rgba(0,0,0,.10);">
  <tr><td style="background:linear-gradient(135deg,#C00000 0%,#7a0000 100%);padding:32px 36px;text-align:center;">
    <div style="font-size:11px;color:rgba(255,255,255,.6);text-transform:uppercase;letter-spacing:3px;margin-bottom:8px;">Ihr pers&#246;nliches</div>
    <div style="font-size:32px;font-weight:900;color:#fff;letter-spacing:-.5px;margin-bottom:4px;">Sofort-Angebot</div>
    <div style="font-size:13px;color:rgba(255,255,255,.75);">RTC-Service &mdash; Technik, Installation, Modernisierung</div>
  </td></tr>
  <tr><td style="padding:32px 36px 0;">
    <p style="margin:0 0 6px;font-size:20px;font-weight:bold;color:#1a1a1a;">Hallo {e(name)},</p>
    <p style="margin:0 0 20px;font-size:15px;color:#666;line-height:1.8;">vielen Dank f&#252;r Ihr Interesse! Hier ist Ihr unverbindlicher Richtpreis &ndash; der <strong style="color:#1a1a1a;">Festpreis</strong> wird nach einer kostenlosen Besichtigung vor Ort festgelegt.</p>
    {typ_row}
  </td></tr>
  <tr><td style="padding:0 36px 24px;">
    <div style="background:#fafafa;border-radius:12px;padding:20px 24px;">
      <div style="font-size:11px;color:#999;text-transform:uppercase;letter-spacing:1.5px;margin-bottom:14px;font-weight:700;">Ihre gew&#228;hlten Leistungen</div>
      <table width="100%" cellpadding="0" cellspacing="0">{service_rows}</table>
    </div>
  </td></tr>
  <tr><td style="padding:0 36px 28px;">
    <table width="100%" cellpadding="0" cellspacing="0" style="background:linear-gradient(135deg,#C00000,#8B0000);border-radius:14px;overflow:hidden;">
      <tr><td style="padding:28px 24px;text-align:center;">
        <div style="font-size:11px;color:rgba(255,255,255,.65);text-transform:uppercase;letter-spacing:2px;margin-bottom:10px;">Ihr Richtpreis gesamt</div>
        <div style="font-size:40px;font-weight:900;color:#fff;letter-spacing:-1.5px;line-height:1;">{pmin:,}&thinsp;&euro; &ndash; {pmax:,}&thinsp;&euro;</div>
        <div style="font-size:12px;color:rgba(255,255,255,.6);margin-top:10px;">inkl. Material &amp; Arbeitsleistung &middot; unverbindlich</div>
      </td></tr>
    </table>
  </td></tr>
  <tr><td style="padding:0 36px 28px;">
    <div style="font-size:11px;color:#999;text-transform:uppercase;letter-spacing:1.5px;margin-bottom:16px;font-weight:700;">Ihre n&#228;chsten Schritte</div>
    <table width="100%" cellpadding="0" cellspacing="0">
      <tr>
        <td style="width:32px;vertical-align:top;padding-top:1px;"><div style="width:26px;height:26px;background:#C00000;border-radius:50%;text-align:center;line-height:26px;font-size:12px;font-weight:900;color:#fff;">1</div></td>
        <td style="padding:0 0 14px 12px;font-size:14px;color:#444;line-height:1.6;"><strong style="color:#1a1a1a;">Kostenlose Besichtigung anfragen</strong><br>Wir kommen zu Ihnen &mdash; kein Risiko, kein Aufwand.</td>
      </tr>
      <tr>
        <td style="width:32px;vertical-align:top;padding-top:1px;"><div style="width:26px;height:26px;background:#C00000;border-radius:50%;text-align:center;line-height:26px;font-size:12px;font-weight:900;color:#fff;">2</div></td>
        <td style="padding:0 0 14px 12px;font-size:14px;color:#444;line-height:1.6;"><strong style="color:#1a1a1a;">Verbindliches Festpreisangebot erhalten</strong><br>Innerhalb von 24 Stunden &mdash; transparent, ohne versteckte Kosten.</td>
      </tr>
      <tr>
        <td style="width:32px;vertical-align:top;padding-top:1px;"><div style="width:26px;height:26px;background:#C00000;border-radius:50%;text-align:center;line-height:26px;font-size:12px;font-weight:900;color:#fff;">3</div></td>
        <td style="padding:0 0 0 12px;font-size:14px;color:#444;line-height:1.6;"><strong style="color:#1a1a1a;">Termin vereinbaren &amp; loslegen</strong><br>Fachgerechte Ausf&#252;hrung nach VDE&thinsp;/&thinsp;DIN durch zertifizierte Techniker.</td>
      </tr>
    </table>
  </td></tr>
  <tr><td style="padding:0 36px 32px;text-align:center;">
    <a href="https://rtc-service.com/anfrage/" style="display:inline-block;background:#C00000;color:#fff;font-size:16px;font-weight:bold;padding:16px 40px;border-radius:10px;text-decoration:none;">&#128203;&nbsp; Jetzt kostenlose Besichtigung anfragen</a>
    <div style="margin-top:14px;">
      <a href="tel:+491727528254" style="display:inline-block;background:#f5f5f5;color:#1a1a1a;font-size:14px;font-weight:bold;padding:11px 20px;border-radius:8px;text-decoration:none;margin-right:8px;">&#128222;&nbsp; 0172 7528254</a>
      <a href="https://wa.me/491727528254" style="display:inline-block;background:#25D366;color:#fff;font-size:14px;font-weight:bold;padding:11px 20px;border-radius:8px;text-decoration:none;">WhatsApp</a>
    </div>
  </td></tr>
  <tr><td style="background:#f8f8f8;padding:20px 36px;text-align:center;border-top:2px solid #f0f0f0;">
    <p style="margin:0 0 4px;font-size:12px;color:#888;font-weight:600;">RTC-Service &mdash; Reik Schwarzjirg</p>
    <p style="margin:0;font-size:11px;color:#bbb;">Veilchenstra&szlig;e 22 &middot; 68753 Wagh&auml;usel &middot; <a href="https://rtc-service.com" style="color:#bbb;text-decoration:none;">rtc-service.com</a></p>
    <p style="margin:8px 0 0;font-size:10px;color:#ccc;">Sie erhalten diese E-Mail, weil Sie auf rtc-service.com ein Sofort-Angebot angefordert haben.</p>
  </td></tr>
</table>
</td></tr>
</table>
</body></html>"""


def _send_anfrage_email(name, leistung, email, telefon, adresse, zusatz_info):
    api_key = getattr(settings, 'RESEND_API_KEY', '')
    if not api_key:
        logger.warning('Mail-Versand übersprungen: RESEND_API_KEY nicht gesetzt')
        return

    text = (
        f"Neue Anfrage über die Website:\n\n"
        f"Name:       {name}\n"
        f"Leistung:   {leistung}\n"
        f"E-Mail:     {email}\n"
        f"Telefon:    {telefon or '–'}\n"
        f"Adresse:    {adresse or '–'}\n\n"
        f"Zusatzinfo:\n{zusatz_info or '–'}"
    )
    html_body = _build_html_email(name, leistung, email, telefon, adresse, zusatz_info)

    payload = json.dumps({
        'from': settings.DEFAULT_FROM_EMAIL,
        'to': [settings.ADMIN_EMAIL],
        'subject': f'[RTC-Service] Neue Anfrage von {name}',
        'text': text,
        'html': html_body,
    }).encode('utf-8')

    req = urllib.request.Request(
        'https://api.resend.com/emails',
        data=payload,
        headers={
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json',
            'User-Agent': 'RTCService-Website/1.0',
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            body = resp.read().decode('utf-8')
            logger.info(
                f'Mail gesendet | an={settings.ADMIN_EMAIL} | '
                f'status={resp.status} | response={body}'
            )
    except urllib.error.HTTPError as e:
        body = e.read().decode('utf-8')
        logger.error(
            f'Resend HTTP-Fehler | status={e.code} | '
            f'from={settings.DEFAULT_FROM_EMAIL} | to={settings.ADMIN_EMAIL} | '
            f'response={body}'
        )
    except Exception as e:
        logger.error(
            f'Mail-Versand fehlgeschlagen | to={settings.ADMIN_EMAIL} | '
            f'fehler={type(e).__name__}: {e}'
        )

    # Kundenbestätigung
    customer_html = _build_customer_anfrage_email(name, leistung)
    customer_payload = json.dumps({
        'from': f'RTC-Service <{settings.DEFAULT_FROM_EMAIL}>',
        'to': [email],
        'reply_to': settings.DEFAULT_FROM_EMAIL,
        'subject': 'Ihre Anfrage bei RTC-Service – wir melden uns!',
        'html': customer_html,
        'text': f'Hallo {name},\n\nvielen Dank für Ihre Anfrage! Wir melden uns innerhalb von 2 Stunden.\n\nLeistung: {leistung}\n\nBei Fragen: 0172 7528254\n\nRTC-Service – Veilchenstraße 22, 68753 Waghäusel',
    }).encode('utf-8')
    customer_req = urllib.request.Request(
        'https://api.resend.com/emails', data=customer_payload,
        headers={'Authorization': f'Bearer {api_key}', 'Content-Type': 'application/json', 'User-Agent': 'RTCService-Website/1.0'},
    )
    try:
        with urllib.request.urlopen(customer_req, timeout=10) as resp:
            logger.info(f'Kundenbestätigung gesendet | an={email} | status={resp.status}')
    except Exception as exc:
        logger.error(f'Kundenbestätigung Fehler | an={email} | {exc}')


def home(request):
    return render(request, 'home.html')


def dienstleistungen(request):
    return render(request, 'dienstleistungen.html')


def ueber_uns(request):
    return render(request, 'ueber-uns.html')


def kontakt(request):
    return HttpResponsePermanentRedirect('/anfrage/')


def anfrage(request):
    if request.method == 'POST':
        ip = request.META.get('REMOTE_ADDR')
        if _is_rate_limited(ip, 'anfrage'):
            logger.warning(f'Anfrage rate-limited: IP {ip}')
            messages.error(request, 'Zu viele Anfragen. Bitte versuchen Sie es später erneut.')
            return redirect('core:anfrage')

        # Honeypot: Bots füllen dieses Feld aus, Menschen nicht
        if request.POST.get('website'):
            logger.warning(f'Honeypot ausgelöst von IP {request.META.get("REMOTE_ADDR")}')
            messages.success(request, 'Danke! Ihre Anfrage wurde gespeichert.')
            return redirect('core:anfrage')

        form = AnfrageForm(request.POST)
        if form.is_valid():
            obj = form.save()
            logger.info(
                f'Anfrage gespeichert: {obj.name} | '
                f'{obj.get_leistung_display()} | {obj.email}'
            )
            thread = threading.Thread(
                target=_send_anfrage_email,
                args=(
                    obj.name,
                    obj.get_leistung_display(),
                    obj.email,
                    obj.telefon,
                    obj.adresse,
                    obj.zusatz_info,
                ),
                daemon=True,
            )
            thread.start()
            messages.success(
                request,
                f'Danke, {obj.name}! Ihre Anfrage wurde gespeichert. '
                f'Unser Team meldet sich innerhalb von 2 Stunden.'
            )
            return redirect('core:anfrage')
    else:
        form = AnfrageForm()
    return render(request, 'anfrage.html', {'form': form})


def leistungen(request):
    return HttpResponsePermanentRedirect('/dienstleistungen/')


def impressum(request):
    return render(request, 'impressum.html')


def datenschutz(request):
    return render(request, 'datenschutz.html')


def agb(request):
    return render(request, 'agb.html')


def standorte(request):
    return render(request, 'standorte.html')


def robots_txt(request):
    site_url = getattr(settings, 'SITE_URL', 'https://rtc-service.com')
    content = (
        "User-agent: *\n"
        "Allow: /\n"
        "Disallow: /admin/\n"
        "Disallow: /accounts/\n"
        "Disallow: /dashboard/\n"
        "Disallow: /kontakt/\n"
        f"Sitemap: {site_url}/sitemap.xml\n"
    )
    return HttpResponse(content, content_type='text/plain; charset=utf-8')


def error_404(request, exception=None):
    return render(request, 'errors/404.html', status=404)


def error_500(request):
    return render(request, 'errors/500.html', status=500)


# ---------------------------------------------------------------------------
# Preisrechner / Sofort-Angebot
# ---------------------------------------------------------------------------

def _build_rechner_reminder_email(name, leistung_label, pmin, pmax):
    e = _html.escape
    return f"""<!DOCTYPE html>
<html lang="de">
<head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head>
<body style="margin:0;padding:0;background:#1a1a1a;font-family:Arial,Helvetica,sans-serif;">
  <table width="100%" cellpadding="0" cellspacing="0" style="background:#1a1a1a;padding:32px 16px;">
    <tr><td align="center">
      <table width="600" cellpadding="0" cellspacing="0" style="max-width:600px;width:100%;background:#242424;border-radius:12px;overflow:hidden;">
        <tr>
          <td style="background:#C00000;padding:28px 36px;text-align:center;">
            <div style="font-size:30px;font-weight:900;color:#fff;letter-spacing:-0.5px;">RTC-Service</div>
          </td>
        </tr>
        <tr>
          <td style="background:#1a1a2e;padding:14px 36px;border-left:4px solid #C00000;">
            <span style="color:#C00000;font-weight:bold;font-size:13px;">&#128336; Erinnerung: Ihr Richtangebot von gestern</span>
          </td>
        </tr>
        <tr>
          <td style="padding:32px 36px;">
            <p style="margin:0 0 8px;font-size:22px;font-weight:bold;color:#f0f0f0;">
              Hallo <span style="color:#C00000;">{e(name)}</span>,
            </p>
            <p style="margin:0 0 24px;font-size:15px;color:#a8a8a8;line-height:1.7;">
              gestern haben Sie auf unserer Website ein kostenloses Richtangebot angefragt.
              Haben Sie alles N&ouml;tige gefunden &ndash; oder k&ouml;nnen wir noch etwas f&uuml;r Sie tun?
            </p>
            <table width="100%" cellpadding="0" cellspacing="0" style="background:#1e1e1e;border-radius:12px;overflow:hidden;margin-bottom:24px;">
              <tr>
                <td style="padding:24px 28px;">
                  <div style="font-size:11px;color:#888;text-transform:uppercase;letter-spacing:1px;margin-bottom:6px;">Ihre angefragte Leistung</div>
                  <div style="font-size:18px;font-weight:bold;color:#fff;margin-bottom:20px;">{e(leistung_label)}</div>
                  <div style="background:#C00000;border-radius:10px;padding:20px 24px;text-align:center;">
                    <div style="font-size:12px;color:#ffb3b3;text-transform:uppercase;letter-spacing:2px;margin-bottom:8px;">Ihr Richtpreis</div>
                    <div style="font-size:34px;font-weight:900;color:#fff;letter-spacing:-1px;">{pmin:,} &euro; &ndash; {pmax:,} &euro;</div>
                    <div style="font-size:12px;color:#ffb3b3;margin-top:6px;">unverbindlich &middot; inkl. Material &amp; Arbeit</div>
                  </div>
                </td>
              </tr>
            </table>
            <p style="margin:0 0 24px;font-size:15px;color:#a8a8a8;line-height:1.7;">
              Der endg&uuml;ltige Festpreis wird nach einer <strong style="color:#f0f0f0;">kostenlosen Besichtigung</strong>
              vor Ort festgelegt &ndash; ohne versteckte Kosten. Jetzt Termin sichern:
            </p>
            <div style="text-align:center;">
              <a href="https://rtc-service.com/anfrage/"
                 style="display:inline-block;background:#C00000;color:#fff;font-size:16px;font-weight:bold;padding:15px 40px;border-radius:8px;text-decoration:none;">
                &#128203;&nbsp; Jetzt kostenlose Besichtigung anfragen &rarr;
              </a>
            </div>
            <p style="margin:24px 0 0;font-size:12px;color:#555;text-align:center;">
              Sie erhalten diese E-Mail, weil Sie gestern auf unserer Website ein Richtangebot angefordert haben.
            </p>
          </td>
        </tr>
        <tr>
          <td style="background:#111;padding:20px 36px;text-align:center;border-top:1px solid #2a2a2a;">
            <p style="margin:0;font-size:11px;color:#555;">
              <a href="https://rtc-service.com" style="color:#777;text-decoration:none;">rtc-service.com</a>
            </p>
            <p style="margin:5px 0 0;font-size:11px;color:#444;">&copy; 2026 RTC-Service &middot; Veilchenstra&szlig;e 22, 68753 Wagh&auml;usel</p>
          </td>
        </tr>
      </table>
    </td></tr>
  </table>
</body>
</html>"""


def _send_rechner_reminder(angebot):
    api_key = getattr(settings, 'RESEND_API_KEY', '')
    if not api_key:
        logger.warning('Reminder übersprungen: RESEND_API_KEY nicht gesetzt')
        return

    html = _build_rechner_reminder_email(angebot.name, angebot.leistung_label, angebot.pmin, angebot.pmax)
    payload = json.dumps({
        'from': settings.DEFAULT_FROM_EMAIL,
        'to': [angebot.email],
        'subject': 'Ihr Richtangebot von gestern – alles geklärt?',
        'html': html,
        'text': (
            f"Hallo {angebot.name},\n\n"
            f"gestern haben Sie ein kostenloses Richtangebot angefragt.\n\n"
            f"Leistung: {angebot.leistung_label}\n"
            f"Richtpreis: {angebot.pmin:,} € – {angebot.pmax:,} €\n\n"
            f"Jetzt kostenlose Besichtigung anfragen:\n"
            f"https://rtc-service.com/anfrage/\n\n"
            f"RTC-Service – Veilchenstraße 22, 68753 Waghäusel"
        ),
    }).encode('utf-8')

    req = urllib.request.Request(
        'https://api.resend.com/emails',
        data=payload,
        headers={
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json',
            'User-Agent': 'RTCService-Website/1.0',
        },
    )
    with urllib.request.urlopen(req, timeout=10) as resp:
        logger.info(f'Reminder gesendet | an={angebot.email} | status={resp.status}')


def send_due_reminders():
    """
    Finds PreisAngebot records that are 24–48h old and haven't received a reminder yet,
    and sends the reminder email. Safe against concurrent workers (optimistic DB claim).
    Returns the number of reminders sent.
    """
    from django.utils import timezone
    from datetime import timedelta
    from .models import PreisAngebot

    now  = timezone.now()
    due  = list(PreisAngebot.objects.filter(
        erinnerung_gesendet=False,
        erstellt_am__lte=now - timedelta(hours=24),
        erstellt_am__gte=now - timedelta(hours=48),
    ))

    sent = 0
    for angebot in due:
        # Claim atomically so multiple workers never double-send
        claimed = PreisAngebot.objects.filter(
            pk=angebot.pk, erinnerung_gesendet=False,
        ).update(erinnerung_gesendet=True)
        if not claimed:
            continue
        try:
            _send_rechner_reminder(angebot)
            sent += 1
        except Exception as exc:
            logger.error(f'Reminder fehlgeschlagen | {angebot.email} | {exc}')
            # Roll back so the next cycle can retry
            PreisAngebot.objects.filter(pk=angebot.pk).update(erinnerung_gesendet=False)

    if sent:
        logger.info(f'Erinnerungen gesendet: {sent}')
    return sent


def preisangebot(request):
    if request.method == 'POST':
        ip = request.META.get('REMOTE_ADDR')
        if _is_rate_limited(ip, 'preisangebot', limit=20):
            return JsonResponse({'ok': False, 'error': 'Zu viele Anfragen. Bitte warten Sie eine Stunde.'}, status=429)

        try:
            data = json.loads(request.body.decode('utf-8'))
        except (ValueError, UnicodeDecodeError):
            return JsonResponse({'ok': False, 'error': 'Ungültige Anfrage'}, status=400)

        if data.get('website'):
            return JsonResponse({'ok': True})

        name      = str(data.get('name', '')).strip()[:200]
        email_raw = str(data.get('email', '')).strip()[:200]
        if not name:
            return JsonResponse({'ok': False, 'error': 'Bitte geben Sie Ihren Namen ein.'}, status=400)
        if not email_raw or not _re.match(r'^\S+@\S+\.\S+$', email_raw):
            return JsonResponse({'ok': False, 'error': 'Bitte geben Sie eine gültige E-Mail-Adresse ein.'}, status=400)

        leistung_label = str(data.get('leistung_label', 'Anfrage')).strip()[:300]
        groesse_label  = str(data.get('groesse_label', '')).strip()[:500]
        try:
            pmin = max(0, int(data.get('pmin', 0)))
            pmax = max(pmin, int(data.get('pmax', 0)))
        except (ValueError, TypeError):
            pmin, pmax = 0, 0

        from .models import PreisAngebot
        PreisAngebot.objects.create(
            name=name, email=email_raw,
            leistung_label=leistung_label,
            groesse_label=groesse_label,
            pmin=pmin, pmax=pmax,
        )

        def _send_estimate():
            api_key = getattr(settings, 'RESEND_API_KEY', '')
            if not api_key:
                return
            e = _html.escape
            html = f"""<html><body style="margin:0;padding:0;background:#f5f5f5;font-family:Arial,sans-serif;">
<table width="100%" cellpadding="0" cellspacing="0" style="background:#f5f5f5;padding:32px 16px;">
<tr><td align="center">
<table width="600" cellpadding="0" cellspacing="0" style="background:#fff;border-radius:12px;overflow:hidden;max-width:600px;">
<tr><td style="background:#C00000;padding:28px 36px;text-align:center;">
<div style="font-size:26px;font-weight:900;color:#fff;letter-spacing:-.5px;">RTC-Service</div>
<div style="font-size:12px;color:rgba(255,255,255,.7);margin-top:4px;text-transform:uppercase;letter-spacing:2px;">Sofort-Angebot</div>
</td></tr>
<tr><td style="padding:32px 36px;">
<p style="margin:0 0 24px;font-size:20px;font-weight:bold;color:#1a1a1a;">Anfrage von <span style="color:#C00000;">{e(name)}</span></p>
<table width="100%" cellpadding="0" cellspacing="0">
<tr><td style="padding:12px 0;border-bottom:1px solid #eee;">
<div style="font-size:11px;color:#888;text-transform:uppercase;letter-spacing:1px;margin-bottom:4px;">Leistung</div>
<div style="font-size:16px;font-weight:bold;color:#1a1a1a;">{e(leistung_label)}</div>
</td></tr>
<tr><td style="padding:12px 0;border-bottom:1px solid #eee;">
<div style="font-size:11px;color:#888;text-transform:uppercase;letter-spacing:1px;margin-bottom:4px;">Umfang</div>
<div style="font-size:15px;color:#333;">{e(groesse_label) if groesse_label else '&ndash;'}</div>
</td></tr>
<tr><td style="padding:12px 0;border-bottom:1px solid #eee;">
<div style="font-size:11px;color:#888;text-transform:uppercase;letter-spacing:1px;margin-bottom:4px;">Richtpreis</div>
<div style="font-size:22px;font-weight:900;color:#C00000;">{pmin:,} &euro; &ndash; {pmax:,} &euro;</div>
</td></tr>
<tr><td style="padding:12px 0;">
<div style="font-size:11px;color:#888;text-transform:uppercase;letter-spacing:1px;margin-bottom:4px;">E-Mail</div>
<div style="font-size:15px;"><a href="mailto:{e(email_raw)}" style="color:#C00000;">{e(email_raw)}</a></div>
</td></tr>
</table>
<div style="margin-top:28px;text-align:center;">
<a href="mailto:{e(email_raw)}" style="display:inline-block;background:#C00000;color:#fff;font-size:15px;font-weight:bold;padding:13px 32px;border-radius:8px;text-decoration:none;">Jetzt antworten</a>
</div>
</td></tr>
<tr><td style="background:#f8f8f8;padding:16px 36px;text-align:center;border-top:1px solid #eee;">
<p style="margin:0;font-size:11px;color:#999;">Automatisch von rtc-service.com generiert</p>
</td></tr>
</table>
</td></tr>
</table>
</body></html>"""
            payload = json.dumps({
                'from': settings.DEFAULT_FROM_EMAIL,
                'to': [settings.ADMIN_EMAIL],
                'subject': f'[RTC-Service Rechner] Anfrage von {name} – {leistung_label}',
                'html': html,
                'text': f'Neue Preisanfrage:\nName: {name}\nE-Mail: {email_raw}\nLeistung: {leistung_label}\nUmfang: {groesse_label}\nRichtpreis: {pmin:,} – {pmax:,} EUR',
            }).encode('utf-8')
            req = urllib.request.Request('https://api.resend.com/emails', data=payload,
                headers={'Authorization': f'Bearer {api_key}', 'Content-Type': 'application/json', 'User-Agent': 'RTCService-Website/1.0'})
            try:
                with urllib.request.urlopen(req, timeout=10) as resp:
                    logger.info(f'Rechner-Mail gesendet | an={settings.ADMIN_EMAIL} | status={resp.status}')
            except urllib.error.HTTPError as exc:
                body = exc.read().decode('utf-8', errors='replace')
                logger.error(f'Rechner-Mail Fehler: {exc.code} | from={settings.DEFAULT_FROM_EMAIL} | to={settings.ADMIN_EMAIL} | response={body}')
            except Exception as exc:
                logger.error(f'Rechner-Mail Fehler: {type(exc).__name__}: {exc}')

            # Kunden-Angebot-Mail
            customer_html = _build_customer_angebot_email(name, leistung_label, groesse_label, pmin, pmax)
            customer_payload = json.dumps({
                'from': f'RTC-Service <{settings.DEFAULT_FROM_EMAIL}>',
                'to': [email_raw],
                'reply_to': settings.DEFAULT_FROM_EMAIL,
                'subject': f'Ihr Sofort-Angebot von RTC-Service – {leistung_label}',
                'html': customer_html,
                'text': f'Hallo {name},\n\nIhr Sofort-Angebot:\nLeistung: {leistung_label}\nRichtpreis: {pmin:,} – {pmax:,} EUR (inkl. Material & Arbeit)\n\nKostenlose Besichtigung: https://rtc-service.com/anfrage/\nTelefon: 0172 7528254\n\nRTC-Service – Veilchenstraße 22, 68753 Waghäusel',
            }).encode('utf-8')
            customer_req = urllib.request.Request(
                'https://api.resend.com/emails', data=customer_payload,
                headers={'Authorization': f'Bearer {api_key}', 'Content-Type': 'application/json', 'User-Agent': 'RTCService-Website/1.0'},
            )
            try:
                with urllib.request.urlopen(customer_req, timeout=10) as resp:
                    logger.info(f'Kunden-Angebot gesendet | an={email_raw} | status={resp.status}')
            except Exception as exc:
                logger.error(f'Kunden-Angebot Fehler | an={email_raw} | {exc}')

        threading.Thread(target=_send_estimate, daemon=True).start()
        logger.info(f'Preisrechner: {name} | {leistung_label} | {pmin}–{pmax} EUR')
        return JsonResponse({'ok': True})

    return render(request, 'preisangebot.html')


def kooperationen(request):
    return render(request, 'kooperationen.html')


def referenzen(request):
    return render(request, 'referenzen.html')
