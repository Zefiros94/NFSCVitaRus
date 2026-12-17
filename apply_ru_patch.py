import os
import sys

def patch_file(filepath, replacements):
    if not os.path.exists(filepath):
        print(f"[ERROR] Файл не найден: {filepath}")
        return False

    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    all_ok = True
    for desc, old_str, new_str, check_already in replacements:
        if check_already and check_already in content:
            print(f"[OK] {filepath}: '{desc}' уже применён.")
            continue
        if old_str not in content:
            print(f"[WARNING] {filepath}: не найдена строка для '{desc}'! Возможно, автор обновил этот участок кода.")
            all_ok = False
        else:
            content = content.replace(old_str, new_str, 1)
            print(f"[PATCHED] {filepath}: '{desc}' успешно применён.")

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    return all_ok

# 1. Хеш русского NFSC.exe
old_sha = 'baaaaec33873d4ba7e4dbae6a5212049ffdcf9679a35d865d7625b4189952fd3'
new_sha = '5079564ca702a0556c5da78981d938a790d16d551f4936b8c3241d6cfd8088fc'

ok1 = patch_file('tools/recompiler/generate.py', [
    ('SHA-256 хеш EXE', old_sha, new_sha, new_sha)
])
ok2 = patch_file('tools/recompiler/spike_nfsc.py', [
    ('SHA-256 хеш EXE', old_sha, new_sha, new_sha)
])

# 2. Русский язык и ветка реестра в main.cpp
ok3 = patch_file('src/nfsc/main.cpp', [
    (
        'Добавление Russian в массив Langs',
        '{ "english", "ENGLISH", "English US" },',
        '{ "russian", "RUSSIAN", "Russian" }, { "english", "ENGLISH", "English US" },',
        '{ "russian"'
    ),
    (
        'Исправление пути реестра (один Electronic Arts)',
        '"Software\\\\Electronic Arts\\\\Electronic Arts\\\\Need for Speed Carbon"',
        '"Software\\\\Electronic Arts\\\\Need for Speed Carbon"',
        None
    )
])

# 3. Дефолтный язык в registry.cpp
ok4 = patch_file('src/lib/registry.cpp', [
    (
        'Дефолтный язык Russian',
        'static const char language[] = "English US";',
        'static const char language[] = "Russian";',
        'static const char language[] = "Russian";'
    )
])

# 4. Кодовая страница 1251 в kernel32.cpp
old_mb = '    for (int i = 0; i < length; ++i)\n        lpWideCharStr[i] = WCHAR(x86::reg8(lpMultiByteStr[i]));'
new_mb = '''    static const uint16_t cp1251_high[128] = {
        0x0402,0x0403,0x201A,0x0453,0x201E,0x2026,0x2020,0x2021,0x20AC,0x2030,0x0409,0x2039,0x040A,0x040C,0x040B,0x040F,
        0x0452,0x2018,0x2019,0x201C,0x201D,0x2022,0x2013,0x2014,0x003F,0x2122,0x0459,0x203A,0x045A,0x045C,0x045B,0x045F,
        0x00A0,0x040E,0x045E,0x0408,0x00A4,0x0490,0x00A6,0x00A7,0x0401,0x00A9,0x0404,0x00AB,0x00AC,0x00AD,0x00AE,0x0407,
        0x00B0,0x00B1,0x0406,0x0456,0x0491,0x00B5,0x00B6,0x00B7,0x0451,0x2116,0x0454,0x00BB,0x0458,0x0405,0x0455,0x0457,
        0x0410,0x0411,0x0412,0x0413,0x0414,0x0415,0x0416,0x0417,0x0418,0x0419,0x041A,0x041B,0x041C,0x041D,0x041E,0x041F,
        0x0420,0x0421,0x0422,0x0423,0x0424,0x0425,0x0426,0x0427,0x0428,0x0429,0x042A,0x042B,0x042C,0x042D,0x042E,0x042F,
        0x0430,0x0431,0x0432,0x0433,0x0434,0x0435,0x0436,0x0437,0x0438,0x0439,0x043A,0x043B,0x043C,0x043D,0x043E,0x043F,
        0x0440,0x0441,0x0442,0x0443,0x0444,0x0445,0x0446,0x0447,0x0448,0x0449,0x044A,0x044B,0x044C,0x044D,0x044E,0x044F
    };
    for (int i = 0; i < length; ++i) {
        const x86::reg8 c = x86::reg8(lpMultiByteStr[i]);
        lpWideCharStr[i] = (c < 0x80 || CodePage == 65001) ? WCHAR(c) : WCHAR(cp1251_high[c - 0x80]);
    }'''

ok5 = patch_file('src/lib/winapi/kernel32.cpp', [
    ('GetACP -> 1251', 'return 1252;', 'return 1251;', 'return 1251;'),
    ('LOCALE_ILANGUAGE -> 0419', 'case 0x0001: return "0409";', 'case 0x0001: return "0419";', 'case 0x0001: return "0419";'),
    ('LOCALE_SABBREVLANGNAME -> RUS', 'case 0x0003: return "ENU";', 'case 0x0003: return "RUS";', 'case 0x0003: return "RUS";'),
    ('LOCALE_SABBREVCTRYNAME -> RUS', 'case 0x0007: return "USA";', 'case 0x0007: return "RUS";', 'case 0x0007: return "RUS";'),
    ('LOCALE_IDEFAULTCODEPAGE -> 866', 'case 0x000b: return "437";', 'case 0x000b: return "866";', 'case 0x000b: return "866";'),
    ('LOCALE_IDEFAULTANSICODEPAGE -> 1251', 'case 0x1004: return "1252";', 'case 0x1004: return "1251";', 'case 0x1004: return "1251";'),
    ('IsValidCodePage(1251)', 'CodePage == 1252 ||', 'CodePage == 1251 || CodePage == 1252 ||', 'CodePage == 1251 ||'),
    ('Таблица CP1251 в MultiByteToWideChar', old_mb, new_mb, 'cp1251_high')
])

# 5. Настройка апдейтера на форк Zefiros94/NFSCVitaRus + SSL callback на conn и req
cert_block = '''        int r = sceHttpsLoadCert(2, pemList, nullptr, nullptr);
        if (r < 0)
        {
            pf::logInfo("update: sceHttpsLoadCert PEM 0x%08x, trying DER", unsigned(r));
            r = sceHttpsLoadCert(2, derList, nullptr, nullptr);
        }
        pf::logInfo("update: GitHub root certificates loaded: 0x%08x", unsigned(r));'''

tpl_old = '''    sceHttpSetResolveTimeOut(s_template, 3 * 1000 * 1000);
    sceHttpSetConnectTimeOut(s_template, 3 * 1000 * 1000);
    sceHttpSetSendTimeOut(s_template, 5 * 1000 * 1000);
    sceHttpSetRecvTimeOut(s_template, 10 * 1000 * 1000);'''

tpl_new = '''    sceHttpSetResolveTimeOut(s_template, 15 * 1000 * 1000);
    sceHttpSetConnectTimeOut(s_template, 15 * 1000 * 1000);
    sceHttpSetSendTimeOut(s_template, 5 * 1000 * 1000);
    sceHttpSetRecvTimeOut(s_template, 20 * 1000 * 1000);'''

conn_old = '''    const int conn = sceHttpCreateConnectionWithURL(s_template, url.c_str(), SCE_TRUE);
    if (conn < 0)'''

conn_new = '''    sceHttpsDisableOption(SCE_HTTPS_FLAG_SERVER_VERIFY | SCE_HTTPS_FLAG_CN_CHECK | SCE_HTTPS_FLAG_KNOWN_CA_CHECK);
    const int conn = sceHttpCreateConnectionWithURL(s_template, url.c_str(), SCE_TRUE);
    if (conn >= 0)
        sceHttpsSetSslCallback(conn, [](unsigned int, void * const *, int, void *) -> int { return 0; }, nullptr);
    if (conn < 0)'''

req_old = '''    if (req >= 0)
    {
        sceHttpAddRequestHeader(req, "Accept", "*/*", SCE_HTTP_HEADER_ADD);'''

req_new = '''    if (req >= 0)
    {
        sceHttpsSetSslCallback(req, [](unsigned int, void * const *, int, void *) -> int { return 0; }, nullptr);
        sceHttpAddRequestHeader(req, "Accept", "*/*", SCE_HTTP_HEADER_ADD);
        sceHttpAddRequestHeader(req, "User-Agent", "NFSCVita-Updater", SCE_HTTP_HEADER_ADD);'''

ok6 = patch_file('src/launcher/update.cpp', [
    (
        'URL релизов на форк Zefiros94/NFSCVitaRus',
        'Swisha33/NFSCVita/releases',
        'Zefiros94/NFSCVitaRus/releases',
        'Zefiros94/NFSCVitaRus/releases'
    ),
    (
        'Отключение ручной загрузки старых сертификатов (используем iTLS-Enso)',
        cert_block,
        '        (void)pemList; (void)derList;',
        '(void)pemList; (void)derList;'
    ),
    (
        'Увеличение таймаутов соединения до 15-20 сек',
        tpl_old,
        tpl_new,
        '15 * 1000 * 1000'
    ),
    (
        'SSL callback на conn и отключение флагов проверки CA',
        conn_old,
        conn_new,
        'sceHttpsSetSslCallback(conn'
    ),
    (
        'SSL callback на req и User-Agent для GitHub API',
        req_old,
        req_new,
        'sceHttpsSetSslCallback(req'
    )
])

print("-" * 50)
if all([ok1, ok2, ok3, ok4, ok5, ok6]):
    print("ГОТОВО: Все патчи успешно применены! Можно запускать сборку VPK.")
else:
    print("ВНИМАНИЕ: Некоторые патчи не применились (см. [WARNING] выше). Не собирайте VPK до исправления.")
    sys.exit(1)
