#pragma once
#include <array>
#include "BottomSheetView.h"
#include "gui/views/Label2DView.h"
#include "IconButton2DView.h"

class IRomBrowserController;
class MaterialColorScheme;
class IFontRepository;

/// @brief Asks for confirmation before leaving the menu for the DS menu.
class QuitBottomSheetView : public BottomSheetView
{
    SHARED_ONLY(QuitBottomSheetView)

public:
    void InitVram(const VramContext& vramContext) override;
    void Update() override;
    void Draw(GraphicsContext& graphicsContext) override;
    bool HandleInput(const InputProvider& inputProvider, FocusManager& focusManager) override;
    SharedPtr<View> MoveFocus(const SharedPtr<View>& currentFocus,
        FocusMoveDirection direction, View* source) override;

    void SetGraphics(const IconButton2DView::VramToken& iconButtonVramToken);

    // "No" is focused first, so that pressing A twice does not turn the console off
    void Focus(FocusManager& focusManager) override
    {
        focusManager.Focus(_buttons[1]);
    }

protected:
    void Close() override;

private:
    IRomBrowserController* _controller;
    const MaterialColorScheme* _materialColorScheme;
    std::array<SharedPtr<Label2DView>, 5> _labels;  // title, two lines, Yes, No
    std::array<SharedPtr<IconButton2DView>, 2> _buttons;  // Yes, No

    QuitBottomSheetView(IRomBrowserController* controller,
        const MaterialColorScheme* materialColorScheme, const IFontRepository* fontRepository);
};
