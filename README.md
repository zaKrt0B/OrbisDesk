# OrbisDesk 09.00 (keyboard fix + kiosk mode)

Built from branch `fixes/keyboard-kiosk-tests` (commit cc44512) of this fork.

`OrbisDesk.pkg` is split into 19 parts because GitHub refuses files over 100 MB.

- Size: 1,811,087,360 bytes
- SHA-256: `67b22b28f766e929f62b71149fded6b01d458de15d78ae97a4400a4710d84611`

## الخطوات (عربي)

1. **التحميل:** اضغط زر **Code** الأخضر ثم **Download ZIP** وفك الضغط.
   أو حمّل الملفات من `OrbisDesk.pkg.001` إلى `OrbisDesk.pkg.019` واحد واحد في نفس المجلد.
2. **الدمج:** شغّل `join.bat` بالضغط عليه مرتين. لازم تطلع رسالة **OK**، وبعدها يكون عندك ملف `OrbisDesk.pkg`.
3. **النقل:** شغّل Payload/FTP في GoldHEN على البلايستيشن.
   - افتح FileZilla واكتب: Host `192.168.1.134`، Port `2121`، واترك اسم المستخدم وكلمة المرور فاضية.
   - انسخ `OrbisDesk.pkg` إلى المجلد `/data/pkg`.
4. **التثبيت:** على البلايستيشن افتح **GoldHEN ← Package Installer** واختر `OrbisDesk.pkg`.
   - لو قال إن البرنامج مثبت من قبل: احذف OrbisDesk من الشاشة الرئيسية (Options ← Delete) وثبته مرة ثانية.
   - ملفاتك في `/data` (قرص C: والألعاب) ما تنحذف مع التطبيق.

**وضع الكيوسك (ما فيه خروج من القائمة):** سوِّ ملف فاضي اسمه `kiosk.on` داخل `/data/wine-prefix/drive_c/orbis/`. ولإلغائه احذف الملف. زر PS يظل شغال كخروج للطوارئ.

**مهم:** ما تم تجربة هذي النسخة على جهاز PS4 حقيقي بعد. لو صار أي شي، أرسل آخر ملف `run-NNNN.log` من `/data/orbisdesk/w303/`.

## Steps (English)

1. **Download:** click the green **Code** button, then **Download ZIP**, and extract it.
   Or download `OrbisDesk.pkg.001` to `OrbisDesk.pkg.019` into one folder.
2. **Join:** double-click `join.bat`. It must say **OK**. You now have `OrbisDesk.pkg`.
   - On Linux or macOS instead: `cat OrbisDesk.pkg.0* > OrbisDesk.pkg && sha256sum OrbisDesk.pkg`
3. **Copy:** enable GoldHEN's FTP.
   - In FileZilla: host `192.168.1.134`, port `2121`, empty user and password.
   - Copy `OrbisDesk.pkg` to `/data/pkg`.
4. **Install:** on the PS4, open **GoldHEN, Package Installer**, then `OrbisDesk.pkg`.
   - If it says it is already installed: delete OrbisDesk from the home screen (Options, Delete) and install again.
   - Your files in `/data` (drive C:, games) are kept.

**Kiosk mode:** create an empty file `/data/wine-prefix/drive_c/orbis/kiosk.on`. The Start menu then has no Exit. Delete the file to turn it off. The PS button stays as the emergency exit.

**Not tested on a console yet.** If something goes wrong, send the newest `run-NNNN.log` from `/data/orbisdesk/w303/`. The lines that matter start with `PWBOOT keyboard_`, `PWBOOT mouse_` and `PWKIOSK`.

## What changed

- **USB keyboard and mouse:** a keyboard or mouse that was not ready when OrbisDesk started is retried about once a second. Before, it stayed dead until a restart.
- **Kiosk mode:** `C:\orbis\kiosk.on` hides **Exit desktop** in the Start menu.

Details: the `fixes/keyboard-kiosk-tests` branch.
