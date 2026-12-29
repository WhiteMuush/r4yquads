#include "common.h"
#include <string.h>
#include <algorithm>
#include <nds/arm9/background.h>
#include <nds/arm9/cache.h>
#include <libtwl/mem/memVram.h>
#include "../ITheme.h"
#include "core/math/SinTable.h"
#include "CustomSubBackground.h"

// Sub engine VRAM offsets. The splash screen (BG1) stays below 0x4000 while it fades out.
#define BITMAP_OFFSET       0x8000      // BG2 bitmap, 16K unit 2
#define TILES_OFFSET        0x14000     // BG0 tiles, 16K unit 5
#define MAP_OFFSET          0x7800      // BG0 map, 2K unit 15
#define TILES_SIZE          (32 * 21 * 64)
#define SPRITE_PALETTE_LCDC 0x06898000  // VRAM H: BG0 extended palette slot

#define ROTATION_SPEED      24          // 1/256 of a wave sample per frame
#define FLOAT_SPEED         (65536 / 180)   // one up and down movement every 3 seconds
#define FLOAT_AMPLITUDE     2           // pixels around the middle position

static bool readToVram(const ITheme& theme, const char* name, void* destination, u32 size)
{
    auto buffer = std::unique_ptr<u32[]>(new(cache_align) u32[(size + 3) / 4]);
    const auto file = std::make_unique<File>();
    if (!theme.OpenThemeFile(*file, name))
        return false;

    u32 bytesRead = 0;
    file->Read(buffer.get(), size, bytesRead);
    file->Close();
    if (bytesRead != size)
        return false;

    for (u32 i = 0; i < size / 4; i++)
        ((vu32*)destination)[i] = buffer[i];
    return true;
}

void CustomSubBackground::Update()
{
    if (!_animated)
        return;

    _rotation += ROTATION_SPEED;
    _floatAngle += FLOAT_SPEED;
    int cos = gSinTable.Cos(_floatAngle).GetRawValue();
    _floatOffset = (FLOAT_AMPLITUDE * ((1 << 14) - cos) + (1 << 13)) >> 14;

    int shift = _rotation >> 8;
    int fraction = _rotation & 0xFF;
    for (int phase = 0; phase < RAY_PHASES; phase++)
    {
        int wave = (_animation.wave[(phase - shift) & (RAY_PHASES - 1)] * (256 - fraction)
            + _animation.wave[(phase - shift - 1) & (RAY_PHASES - 1)] * fraction) >> 8;
        for (int level = 0; level < RAY_LEVELS; level++)
        {
            int glow = _animation.levels[level][0];
            int ray = _animation.levels[level][1] * wave / 255;
            u16 color = 0x8000;
            for (int channel = 0; channel < 3; channel++)
            {
                int value = (glow * _animation.glowColor[channel] + ray * _animation.rayColor[channel]) / 255;
                color |= (std::min(value, 255) >> 3) << (5 * channel);
            }
            _rayPalette[level * RAY_PHASES + phase] = color;
        }
    }
}

void CustomSubBackground::VBlank()
{
    if (_animated)
    {
        // index 0 is the backdrop, the ray colors follow it
        for (int i = 0; i < RAY_LEVELS * RAY_PHASES; i++)
            BG_PALETTE_SUB[1 + i] = _rayPalette[i];

        REG_DISPCNT_SUB = (REG_DISPCNT_SUB & ~0xF) | 5 | (5 << 8);
        REG_BG0CNT_SUB = BG_32x32 | BG_PRIORITY_2 | BG_COLOR_256 | BG_MAP_BASE(15) | BG_TILE_BASE(5);
        REG_BG0HOFS_SUB = 0;
        REG_BG0VOFS_SUB = -_floatOffset & 0x1FF;
        REG_BG2CNT_SUB = BG_BMP8_256x256 | BG_PRIORITY_3 | BG_MAP_BASE(2);
    }
    else
    {
        REG_DISPCNT_SUB = (REG_DISPCNT_SUB & ~0xF) | 5 | (4 << 8);
        REG_BG2CNT_SUB = BG_BMP16_256x256 | BG_PRIORITY_3 | BG_COLOR_16 | BG_MAP_BASE(2);
    }

    REG_BG2HOFS_SUB = 0;
    REG_BG2VOFS_SUB = 0;
    REG_BG2X_SUB = 0;
    REG_BG2Y_SUB = 0;
    REG_BG2PA_SUB = 256;
    REG_BG2PB_SUB = 0;
    REG_BG2PC_SUB = 0;
    REG_BG2PD_SUB = 256;
}

bool CustomSubBackground::LoadAnimation(const ITheme& theme)
{
    const auto file = std::make_unique<File>();
    if (!theme.OpenThemeFile(*file, "topanim.bin"))
        return false;

    u32 bytesRead = 0;
    file->Read(&_animation, sizeof(_animation), bytesRead);
    file->Close();

    u8* vram = (u8*)BG_GFX_SUB;
    u16 palette[256];
    const auto paletteFile = std::make_unique<File>();
    if (bytesRead != sizeof(_animation) || !theme.OpenThemeFile(*paletteFile, "toppltt.bin"))
        return false;

    paletteFile->Read(palette, sizeof(palette), bytesRead);
    paletteFile->Close();
    if (bytesRead != sizeof(palette)
        || !readToVram(theme, "toprays.bin", vram + BITMAP_OFFSET, 256 * 192)
        || !readToVram(theme, "toptiles.bin", vram + TILES_OFFSET, TILES_SIZE))
        return false;

    for (int i = 0; i < 256; i++)
        BG_PALETTE_SUB[i] = palette[i];

    mem_setVramHMapping(MEM_VRAM_H_LCDC);
    bool spritePaletteLoaded = readToVram(theme, "topspritepltt.bin", (void*)SPRITE_PALETTE_LCDC, 512);
    mem_setVramHMapping(MEM_VRAM_H_SUB_BG_EXT_PLTT_SLOT_0123);

    // the foreground image is 256x168: its tiles are laid out in order, tile 0 (empty) fills the rest
    vu16* map = (vu16*)(vram + MAP_OFFSET);
    for (int i = 0; i < 32 * 32; i++)
        map[i] = i < 32 * 21 ? i : 0;

    return spritePaletteLoaded;
}

void CustomSubBackground::LoadResources(const ITheme& theme, const VramContext& vramContext)
{
    _animated = LoadAnimation(theme);
    if (_animated)
    {
        Update();
        return;
    }

    readToVram(theme, "topbg.bin", (u8*)BG_GFX_SUB + BITMAP_OFFSET, 256 * 192 * 2);
}
