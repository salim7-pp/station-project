الخطوة 0: في station.html غيّر USERNAME في السطر
          var SERVER='https://USERNAME.pythonanywhere.com'
          إلى اسم حسابك في PythonAnywhere.

أولاً: الموقع على PythonAnywhere
1) أنشئ حساباً مجانياً على pythonanywhere.com
2) من تبويب Files ارفع app.py و station.html و requirements.txt إلى /home/USERNAME/mysite/
3) تبويب Web -> Add a new web app -> Flask -> المسار /home/USERNAME/mysite/app.py
   (في ملف WSGI اجعل: from app import app as application) ثم Reload.
4) افتح https://USERNAME.pythonanywhere.com

الدخول الأول (المدير):
   اسم المستخدم: admin     كلمة المرور: ChangeMe-123
   غيّر كلمة المرور فوراً من زر «كلمة المرور» أعلى الصفحة.
   (يمكنك تغيير القيمتين في app.py قبل الرفع. تُستعمل مرة واحدة عند إنشاء قاعدة البيانات.)

إضافة العمال: تبويب «العمال» (للمدير فقط) -> الاسم الظاهر + اسم المستخدم + كلمة المرور.

الصلاحيات:
 - المدير: كل الأقسام + حذف السجلات + إدارة العمال + المشتريات والتحويلات والمخزون والتقارير.
 - العامل: المؤشر والمبيعات والمصاريف وتسديد الديون فقط، بدون حذف.
 - اسم العامل يُسجَّل على الخادم تلقائياً مع كل سجل ويظهر في الوصولات والجداول والتقارير.

برنامج exe (ويندوز): ادخل مجلد desktop وشغّل build_exe.bat (يحتاج Python).
