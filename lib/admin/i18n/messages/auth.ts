import type { Messages } from "../translate";

export const ru = {
  "E-poçt və ya şifrə yanlışdır.": "Неверная эл. почта или пароль.",
  "Hesabınız deaktiv edilib.": "Ваша учётная запись отключена.",
  "Link etibarsızdır və ya vaxtı keçib. Yeni link istəyin.":
    "Ссылка недействительна или устарела. Запросите новую ссылку.",
  "Şifrə çox qısadır.": "Пароль слишком короткий.",
  "Şifrə çox uzundur.": "Пароль слишком длинный.",
  "Xəta baş verdi. Yenidən cəhd edin.": "Произошла ошибка. Попробуйте ещё раз.",
  "Çox cəhd edildi. Bir dəqiqə sonra yenidən yoxlayın.":
    "Слишком много попыток. Попробуйте снова через минуту.",
  Giriş: "Вход",
  "İdarə panelinə daxil olmaq üçün e-poçt və şifrənizi yazın.":
    "Введите эл. почту и пароль, чтобы войти в панель управления.",
  "E-poçt": "Эл. почта",
  Şifrə: "Пароль",
  Yoxlanılır: "Проверка",
  "Daxil ol": "Войти",
  "Şifrəni unutmusunuz?": "Забыли пароль?",
  "Şifrənin bərpası": "Восстановление пароля",
  "E-poçtunuzu yazın, yeni şifrə təyin etmək üçün link göndərək.":
    "Введите эл. почту, и мы отправим ссылку для установки нового пароля.",
  "Girişə qayıt": "Вернуться ко входу",
  "Ana səhifəyə qayıt": "На главную страницу",
  "Bu ünvan sistemdə varsa, {email} poçtuna link göndərdik. Link 24 saat etibarlıdır.":
    "Если этот адрес есть в системе, мы отправили ссылку на {email}. Ссылка действует 24 часа.",
  Göndərilir: "Отправка",
  "Link göndər": "Отправить ссылку",
  "Yeni şifrə": "Новый пароль",
  "Ən azı 10 simvoldan ibarət şifrə seçin.": "Выберите пароль не короче 10 символов.",
  "Yeni link istə": "Запросить новую ссылку",
  "Şifrə təyin olundu. İndi daxil ola bilərsiniz.": "Пароль установлен. Теперь можно войти.",
  "Şifrəni təkrarlayın": "Повторите пароль",
  Saxlanılır: "Сохранение…",
  "Şifrəni saxla": "Сохранить пароль",
  "Şifrəni göstər": "Показать пароль",
  "Şifrəni gizlət": "Скрыть пароль",
  "byismayilov22 idarə paneli": "Панель управления byismayilov22",
} satisfies Messages;

export const en: Record<keyof typeof ru, string> = {
  "E-poçt və ya şifrə yanlışdır.": "Incorrect email or password.",
  "Hesabınız deaktiv edilib.": "Your account has been deactivated.",
  "Link etibarsızdır və ya vaxtı keçib. Yeni link istəyin.":
    "The link is invalid or has expired. Request a new link.",
  "Şifrə çox qısadır.": "The password is too short.",
  "Şifrə çox uzundur.": "The password is too long.",
  "Xəta baş verdi. Yenidən cəhd edin.": "Something went wrong. Try again.",
  "Çox cəhd edildi. Bir dəqiqə sonra yenidən yoxlayın.":
    "Too many attempts. Try again in a minute.",
  Giriş: "Sign in",
  "İdarə panelinə daxil olmaq üçün e-poçt və şifrənizi yazın.":
    "Enter your email and password to sign in to the dashboard.",
  "E-poçt": "Email",
  Şifrə: "Password",
  Yoxlanılır: "Checking",
  "Daxil ol": "Sign in",
  "Şifrəni unutmusunuz?": "Forgot your password?",
  "Şifrənin bərpası": "Password recovery",
  "E-poçtunuzu yazın, yeni şifrə təyin etmək üçün link göndərək.":
    "Enter your email and we will send a link to set a new password.",
  "Girişə qayıt": "Back to sign in",
  "Ana səhifəyə qayıt": "Back to the home page",
  "Bu ünvan sistemdə varsa, {email} poçtuna link göndərdik. Link 24 saat etibarlıdır.":
    "If this address is in the system, we sent a link to {email}. The link is valid for 24 hours.",
  Göndərilir: "Sending",
  "Link göndər": "Send link",
  "Yeni şifrə": "New password",
  "Ən azı 10 simvoldan ibarət şifrə seçin.": "Choose a password of at least 10 characters.",
  "Yeni link istə": "Request a new link",
  "Şifrə təyin olundu. İndi daxil ola bilərsiniz.": "Password set. You can sign in now.",
  "Şifrəni təkrarlayın": "Repeat the password",
  Saxlanılır: "Saving…",
  "Şifrəni saxla": "Save password",
  "Şifrəni göstər": "Show password",
  "Şifrəni gizlət": "Hide password",
  "byismayilov22 idarə paneli": "byismayilov22 dashboard",
};
