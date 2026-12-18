import base64, os, subprocess

def speak_fa(text, language='fa'):
    en=language=='en'
    if not text.strip(): return False, 'No text' if en else 'متنی برای خواندن وجود ندارد.'
    if os.name!='nt': return False, 'Windows speech required' if en else 'پخش صدا نیازمند ویندوز است.'
    payload=base64.b64encode(text.encode('utf-8')).decode('ascii')
    culture='en' if en else 'fa'
    script=f"""Add-Type -AssemblyName System.Speech
$s=New-Object System.Speech.Synthesis.SpeechSynthesizer
$v=$s.GetInstalledVoices() | Where-Object {{ $_.Enabled -and $_.VoiceInfo.Culture.Name -like '{culture}-*' }} | Select-Object -First 1
if (!$v) {{ exit 2 }}
$s.SelectVoice($v.VoiceInfo.Name)
$s.Speak([Text.Encoding]::UTF8.GetString([Convert]::FromBase64String('{payload}')))
"""
    try:
        subprocess.Popen(['powershell.exe','-NoProfile','-EncodedCommand',base64.b64encode(script.encode('utf-16le')).decode('ascii')],creationflags=0x08000000)
        return True, 'Speech requested (matching installed voice required)' if en else 'درخواست خواندن ارسال شد؛ صدای فارسی باید نصب باشد.'
    except OSError: return False, 'Speech launch failed' if en else 'خطای اجرای صدا'
