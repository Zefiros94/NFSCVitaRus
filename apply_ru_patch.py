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
        if new_str in content:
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
        '"Software\\\\Electronic Arts\\\\Electronic Arts\\\\Need for Speed Carbon", true);\n            const char* name',
        '"Software\\\\Electronic Arts\\\\Need for Speed Carbon", true);\n            const char* name',
        '"Software\\\\Electronic Arts\\\\Need for Speed Carbon", true);'
    )
])

# 3. Дефолтный язык в registry.cpp
ok4 = patch_file('src/lib/registry.cpp', [
    (
        'Дефолтный язык Russian',
        'static const char language[] = "English US";',
        'static const char language[] = "Russian";',
        'static const char language[] = "Russian";'
    ),
    (
        'Исправление пути реестра в seedDefaults (один Electronic Arts)',
        '"Software\\\\Electronic Arts\\\\Electronic Arts\\\\Need for Speed Carbon"',
        '"Software\\\\Electronic Arts\\\\Need for Speed Carbon"',
        '"Software\\\\Electronic Arts\\\\Need for Speed Carbon"'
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
    ('Таблица CP1251 в MultiByteToWideChar', old_mb, new_mb, 'cp1251_high'),
    (
        'Обратная таблица CP1251 в WideCharToMultiByte',
        '''    for (int i = 0; i < length; ++i)
    {
        const WCHAR c = lpWideCharStr[i];
        if (c < 0x100)
        {
            lpMultiByteStr[i] = char(c);
        }
        else
        {
            lpMultiByteStr[i] = lpDefaultChar ? *lpDefaultChar : '?';
            if (lpUsedDefaultChar)
                *lpUsedDefaultChar = 1;
        }
    }''',
        '''    static const uint16_t cp1251_rev[128] = {
        0x0402,0x0403,0x201A,0x0453,0x201E,0x2026,0x2020,0x2021,0x20AC,0x2030,0x0409,0x2039,0x040A,0x040C,0x040B,0x040F,
        0x0452,0x2018,0x2019,0x201C,0x201D,0x2022,0x2013,0x2014,0x003F,0x2122,0x0459,0x203A,0x045A,0x045C,0x045B,0x045F,
        0x00A0,0x040E,0x045E,0x0408,0x00A4,0x0490,0x00A6,0x00A7,0x0401,0x00A9,0x0404,0x00AB,0x00AC,0x00AD,0x00AE,0x0407,
        0x00B0,0x00B1,0x0406,0x0456,0x0491,0x00B5,0x00B6,0x00B7,0x0451,0x2116,0x0454,0x00BB,0x0458,0x0405,0x0455,0x0457,
        0x0410,0x0411,0x0412,0x0413,0x0414,0x0415,0x0416,0x0417,0x0418,0x0419,0x041A,0x041B,0x041C,0x041D,0x041E,0x041F,
        0x0420,0x0421,0x0422,0x0423,0x0424,0x0425,0x0426,0x0427,0x0428,0x0429,0x042A,0x042B,0x042C,0x042D,0x042E,0x042F,
        0x0430,0x0431,0x0432,0x0433,0x0434,0x0435,0x0436,0x0437,0x0438,0x0439,0x043A,0x043B,0x043C,0x043D,0x043E,0x043F,
        0x0440,0x0441,0x0442,0x0443,0x0444,0x0445,0x0446,0x0447,0x0448,0x0449,0x044A,0x044B,0x044C,0x044D,0x044E,0x044F
    };
    for (int i = 0; i < length; ++i)
    {
        const WCHAR c = lpWideCharStr[i];
        if (c < 0x80)
        {
            lpMultiByteStr[i] = char(c);
        }
        else if (CodePage == 1252 && c < 0x100)
        {
            lpMultiByteStr[i] = char(c);
        }
        else
        {
            bool mapped = false;
            for (int j = 0; j < 128; ++j)
            {
                if (cp1251_rev[j] == c && c != 0x003F)
                {
                    lpMultiByteStr[i] = char(0x80 + j);
                    mapped = true;
                    break;
                }
            }
            if (!mapped)
            {
                lpMultiByteStr[i] = lpDefaultChar ? *lpDefaultChar : '?';
                if (lpUsedDefaultChar)
                    *lpUsedDefaultChar = 1;
            }
        }
    }''',
        'cp1251_rev'
    )
])

# 5. Настройка апдейтера на форк Zefiros94/NFSCVitaRus
ok6 = patch_file('src/launcher/update.cpp', [
    (
        'URL релизов на форк Zefiros94/NFSCVitaRus',
        'Swisha33/NFSCVita/releases',
        'Zefiros94/NFSCVitaRus/releases',
        'Zefiros94/NFSCVitaRus/releases'
    ),
    (
        'Увеличение таймаута DNS до 15 сек',
        'sceHttpSetResolveTimeOut(s_template, 3 * 1000 * 1000);',
        'sceHttpSetResolveTimeOut(s_template, 15 * 1000 * 1000);',
        '15 * 1000 * 1000'
    ),
    (
        'Увеличение таймаута соединения до 15 сек',
        'sceHttpSetConnectTimeOut(s_template, 3 * 1000 * 1000);',
        'sceHttpSetConnectTimeOut(s_template, 15 * 1000 * 1000);',
        'sceHttpSetConnectTimeOut(s_template, 15 * 1000 * 1000);'
    )
])

# [UPSTREAMED в v0.8.8] Автор добавил аналогичный резерв phycont_reserve_kb (18432 KB) в gxm_render.cpp:
# # 6. Резерв 12 МБ phycont в gxm_render.cpp для аппаратного видеодекодера в 960x544
# phy_old = '    SceUID uid = allocChunk(m_name, m_type, &size, minimum);'
# phy_new = '''    SceUID uid = -1;
#     bool skipPhycont = false;
#     if (phycont)
#     {
#         static constexpr uint32_t PhycontFloor = 20u * 1024u * 1024u;
#         SceKernelFreeMemorySizeInfo pinfo;
#         memset(&pinfo, 0, sizeof(pinfo));
#         pinfo.size = sizeof(pinfo);
#         const uint32_t freePhy = sceKernelGetFreeMemorySize(&pinfo) >= 0 && pinfo.size_phycont > 0
#                                ? uint32_t(pinfo.size_phycont) : 0u;
#         if (freePhy < PhycontFloor + minimum)
#             skipPhycont = true;
#         else if (freePhy < PhycontFloor + size)
#             size = (freePhy - PhycontFloor) & ~4095u;
#     }
#     if (!skipPhycont)
#         uid = allocChunk(m_name, m_type, &size, minimum);'''
# 
# ok7 = patch_file('src/platform/gxm/gxm_render.cpp', [
#     (
#         'Резерв 12 МБ phycont для аппаратного декодера видео в 960x544',
#         phy_old,
#         phy_new,
#         'PhycontFloor'
#     )
# ])
# 
# 

# [UPSTREAMED в v0.8.6] Автор интегрировал этот фикс в официальный код:
# # 7. Использование sceIoOpen вместо fopen для MP4-роликов (обход лимита FILE* при 100+ открытых файлах)
# old_mp4_fn = """bool open(FILE* file, Track* track)
# {
#     fseek(file, 0, SEEK_END);
#     const long long fileSize = ftell(file);
#     long long position = 0;
#     std::vector<uint8_t> moov;
#     while (position + 8 <= fileSize)
#     {
#         uint8_t header[16];
#         fseek(file, long(position), SEEK_SET);
#         if (fread(header, 1, 8, file) != 8)
#             break;
#         uint64_t size = be32(header);
#         size_t headerSize = 8;
#         if (size == 1)
#         {
#             if (fread(header + 8, 1, 8, file) != 8)
#                 break;
#             size = be64(header + 8);
#             headerSize = 16;
#         }
#         else if (size == 0)
#         {
#             size = uint64_t(fileSize - position);
#         }
#         if (size < headerSize || position + (long long)size > fileSize)
#             break;
#         if (be32(header + 4) == fourcc("moov"))
#         {
#             moov.resize(size_t(size) - headerSize);
#             fseek(file, long(position + headerSize), SEEK_SET);
#             if (fread(moov.data(), 1, moov.size(), file) != moov.size())
#                 moov.clear();
#             break;
#         }
#         position += (long long)size;
#     }"""
# 
# new_mp4_fn = """bool open(SceUID file, Track* track)
# {
#     const SceOff fileSize = sceIoLseek(file, 0, SCE_SEEK_END);
#     SceOff position = 0;
#     std::vector<uint8_t> moov;
#     while (position + 8 <= fileSize)
#     {
#         uint8_t header[16];
#         sceIoLseek(file, position, SCE_SEEK_SET);
#         if (sceIoRead(file, header, 8) != 8)
#             break;
#         uint64_t size = be32(header);
#         size_t headerSize = 8;
#         if (size == 1)
#         {
#             if (sceIoRead(file, header + 8, 8) != 8)
#                 break;
#             size = be64(header + 8);
#             headerSize = 16;
#         }
#         else if (size == 0)
#         {
#             size = uint64_t(fileSize - position);
#         }
#         if (size < headerSize || position + (SceOff)size > fileSize)
#             break;
#         if (be32(header + 4) == fourcc("moov"))
#         {
#             moov.resize(size_t(size) - headerSize);
#             sceIoLseek(file, position + SceOff(headerSize), SCE_SEEK_SET);
#             if (sceIoRead(file, moov.data(), SceSize(moov.size())) != int(moov.size()))
#                 moov.clear();
#             break;
#         }
#         position += (SceOff)size;
#     }"""
# 
# ok8 = patch_file('src/platform/mp4.cpp', [
#     ('Заголовок psp2/io/fcntl.h в mp4.cpp', '#include <platform/mp4.h>', '#include <platform/mp4.h>\n#include <psp2/io/fcntl.h>', 'psp2/io/fcntl.h'),
#     ('Замена FILE* на SceUID в mp4.cpp', old_mp4_fn, new_mp4_fn, 'bool open(SceUID file, Track* track)')
# ])
# 
# ok9 = patch_file('include/platform/mp4.h', [
#     ('Заголовок psp2/types.h в mp4.h', '#include <cstdio>', '#include <psp2/types.h>', 'psp2/types.h'),
#     ('Замена FILE* на SceUID в mp4.h', 'bool open(FILE* file, Track* track);', 'bool open(SceUID file, Track* track);', 'bool open(SceUID file, Track* track);')
# ])
# 
# ok10 = patch_file('src/platform/video.cpp', [
#     ('Заголовки lib/file.h и psp2/io/fcntl.h в video.cpp', '#include <psp2/kernel/sysmem.h>', '#include <lib/file.h>\n#include <psp2/io/fcntl.h>\n#include <psp2/kernel/sysmem.h>', 'psp2/io/fcntl.h'),
#     ('Поле SceUID file в video.cpp', 'FILE* file = nullptr;', 'SceUID file = -1;', 'SceUID file = -1;'),
#     ('sceIoOpen в video.cpp', '    file = fopen(path, "rb");\n    if (!file)\n        return false;', '    for (int attempt = 0; attempt < 8; ++attempt)\n    {\n        file = sceIoOpen(path, SCE_O_RDONLY, 0);\n        if (file >= 0 || unsigned(file) != 0x80010018u || !win32::File::parkIdle())\n            break;\n    }\n    if (file < 0)\n    {\n        pf::logError("video: sceIoOpen %s failed: 0x%08X", path, unsigned(file));\n        return false;\n    }', 'sceIoOpen(path'),
#     ('sceIoRead в video.cpp', '        if (fseek(file, long(track.offsets[i]), SEEK_SET) != 0 || fread(sample.data(), 1, sample.size(), file) != sample.size())\n            break;', '        if (sceIoLseek(file, SceOff(track.offsets[i]), SCE_SEEK_SET) < 0 || sceIoRead(file, sample.data(), SceSize(sample.size())) != int(sample.size()))\n            break;', 'sceIoLseek(file'),
#     ('sceIoClose в video.cpp', '    if (file)\n        fclose(file);\n    file = nullptr;', '    if (file >= 0)\n        sceIoClose(file);\n    file = -1;', 'sceIoClose(file)')
# ])
# 


# 9. Добавление russian и разрешений 736x416 / 800x448 в LiveArea Settings и widescreen
ok_res1 = patch_file('src/nfsc/racing_resolution.h', [
    (
        'Добавление Racing736x416 и Racing800x448 в enum',
        'enum RacingResolution { Racing640x480, Racing960x544, RacingManual };',
        'enum RacingResolution { Racing640x480, Racing960x544, RacingManual, Racing736x416, Racing800x448 };',
        'Racing800x448'
    )
])

ws_mode_old = '        s_mode = value == "960x544" ? Racing960x544 : (value == "manual" || value == "game") ? RacingManual : Racing640x480;'
ws_mode_new = '        s_mode = value == "960x544" ? Racing960x544 : value == "736x416" ? Racing736x416 : value == "800x448" ? Racing800x448 : (value == "manual" || value == "game") ? RacingManual : Racing640x480;'

ws_log_old = '        pf::logInfo("screen: racing resolution %s", s_mode == Racing960x544 ? "960x544 (fixed)"'
ws_log_new = '        pf::logInfo("screen: racing resolution %s", s_mode == Racing960x544 ? "960x544 (fixed)" : s_mode == Racing736x416 ? "736x416 (fixed)" : s_mode == Racing800x448 ? "800x448 (fixed)"'

ws_sz_old = '    rc::st32(width, mode == Racing960x544 ? 960 : 640);\n    rc::st32(height, mode == Racing960x544 ? 544 : 480);'
ws_sz_new = '    static const reg32 Size[][2] = { {640,480}, {960,544}, {0,0}, {736,416}, {800,448} };\n    rc::st32(width, Size[mode][0]);\n    rc::st32(height, Size[mode][1]);'

ok_res2 = patch_file('src/nfsc/widescreen.cpp', [
    ('Разбор 736x416 и 800x448 в racingResolutionMode()', ws_mode_old, ws_mode_new, 'Racing800x448'),
    ('Лог 736x416 и 800x448 в racingResolutionMode()', ws_log_old, ws_log_new, '800x448 (fixed)'),
    ('Таблица размеров 736x416 и 800x448 в sub_712ac0()', ws_sz_old, ws_sz_new, '{800,448}')
])

ok_set = patch_file('src/platform/settings_table.cpp', [
    (
        'Добавление russian в меню Settings LiveArea',
        '"auto|english|english_uk|',
        '"auto|russian|english|english_uk|',
        '"auto|russian|'
    ),
    (
        'Добавление 736x416 и 800x448 в меню Settings LiveArea',
        '"640x480|960x544|manual"',
        '"640x480|736x416|800x448|960x544|manual"',
        '800x448'
    )
])


# 10. Настройка резкости дальних текстур (texture_sharpness = 0..4, по умолчанию 0)
ok_sharp1 = patch_file('src/platform/gxm/gxm_render.cpp', [
    (
        'Поддержка texture_sharpness в gxm_render.cpp',
        'sceGxmTextureSetLodBias(&t->texture, 31);',
        'static const int s_sharp = std::max(0, std::min(4, Config::getInt("texture_sharpness", 0)));\n    sceGxmTextureSetLodBias(&t->texture, 31 - s_sharp);',
        'texture_sharpness'
    )
])

ok_sharp2 = patch_file('src/platform/settings_table.cpp', [
    (
        'Добавление texture_sharpness в меню Settings LiveArea',
        'ENUM("racing_resolution",',
        'INT("texture_sharpness", Display, 0, 0, 4, 1, "Sharper distant textures; higher may shimmer.", 0),\n    ENUM("racing_resolution",',
        'texture_sharpness'
    )
])

print("-" * 50)
if all([ok1, ok2, ok3, ok4, ok5, ok6, ok_res1, ok_res2, ok_set, ok_sharp1, ok_sharp2]):
    print("ГОТОВО: Все патчи успешно применены! Можно запускать сборку VPK.")
else:
    print("ВНИМАНИЕ: Некоторые патчи не применились (см. [WARNING] выше). Не собирайте VPK до исправления.")
    sys.exit(1)
