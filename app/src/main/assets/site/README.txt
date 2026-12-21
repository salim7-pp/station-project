بناء ملف APK مجاناً بدون Android Studio:
0) افتح www/index.html وغيّر USERNAME إلى اسم حسابك في PythonAnywhere (نفس الملف المستخدم في الموقع والـ exe).
1) أنشئ حساباً على github.com ومستودعاً جديداً (Repository).
2) ارفع كل محتويات هذا المجلد (بما فيها المجلد المخفي .github).
3) تبويب Actions -> Build APK -> Run workflow، وانتظر نحو 5 دقائق.
4) من صفحة التشغيل نزّل Artifact باسم StationFuel-apk وفك الضغط لتجد app-debug.apk.
5) انقله للهاتف وثبّته (اسمح بالتثبيت من مصادر غير معروفة).

التزامن: الموقع و exe و apk كلها تتصل بنفس الخادم على PythonAnywhere بنفس كلمة السر، فأي تعديل يظهر في الجميع خلال ثوانٍ.
