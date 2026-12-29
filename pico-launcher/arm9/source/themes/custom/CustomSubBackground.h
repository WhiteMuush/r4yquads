#pragma once
#include "../background/IThemeBackground.h"

/// @brief Top screen background of a custom theme. It is a still 15 bit bitmap (topbg.bin), unless
///        the theme also has topanim.bin: then the rays turn and the foreground image floats.
class CustomSubBackground : public IThemeBackground
{
public:
    void Update() override;
    void VBlank() override;
    void LoadResources(const ITheme& theme, const VramContext& vramContext) override;

private:
    static constexpr int RAY_LEVELS = 12;
    static constexpr int RAY_PHASES = 16;

    struct AnimationInfo
    {
        u8 glowColor[3];
        u8 rayColor[3];
        u8 wave[RAY_PHASES];
        u8 levels[RAY_LEVELS][2];
    };

    bool _animated = false;
    AnimationInfo _animation;
    u16 _rayPalette[RAY_LEVELS * RAY_PHASES];
    u32 _rotation = 0;
    u16 _floatAngle = 0;
    int _floatOffset = 0;

    bool LoadAnimation(const ITheme& theme);
};
