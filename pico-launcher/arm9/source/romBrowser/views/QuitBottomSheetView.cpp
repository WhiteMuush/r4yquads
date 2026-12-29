#include "common.h"
#include "gui/GraphicsContext.h"
#include "gui/VramContext.h"
#include "gui/IVramManager.h"
#include "gui/input/InputProvider.h"
#include "themes/material/MaterialColorScheme.h"
#include "themes/IFontRepository.h"
#include "../IRomBrowserController.h"
#include "checkIcon.h"
#include "closeIcon.h"
#include "QuitBottomSheetView.h"

static const struct { const char16_t* text; int x; int y; } sTexts[] =
{
    { u"Return to DS menu?", 20, 16 },
    { u"The console will turn off.", 20, 46 },
    { u"Hold START while turning it on.", 20, 62 },
    { u"Yes", 68, 102 },
    { u"No", 164, 102 }
};

QuitBottomSheetView::QuitBottomSheetView(IRomBrowserController* controller,
    const MaterialColorScheme* materialColorScheme, const IFontRepository* fontRepository)
    : _controller(controller), _materialColorScheme(materialColorScheme)
{
    for (u32 i = 0; i < _labels.size(); i++)
    {
        _labels[i] = Label2DView::CreateShared(i < 3 ? 200 : 40, 16, 40,
            fontRepository->GetFont(i == 0 ? FontType::Medium11 : FontType::Regular10));
        _labels[i]->SetText(sTexts[i].text);
        AddChildTail(_labels[i].GetPointer());
    }
    for (auto& button : _buttons)
    {
        button = IconButton2DView::CreateShared(IconButtonView::Type::Tonal,
            IconButtonView::State::ToggleUnselected, md::sys::color::surfaceContainerLow,
            _materialColorScheme);
        AddChildTail(button.GetPointer());
    }
    _buttons[0]->SetAction([] (IconButtonView* sender, void* arg)
    {
        reinterpret_cast<QuitBottomSheetView*>(arg)->_controller->PowerOff();
    }, this);
    _buttons[1]->SetAction([] (IconButtonView* sender, void* arg)
    {
        reinterpret_cast<QuitBottomSheetView*>(arg)->Close();
    }, this);
}

void QuitBottomSheetView::InitVram(const VramContext& vramContext)
{
    BottomSheetView::InitVram(vramContext);
    const auto objVramManager = vramContext.GetObjVramManager();
    if (objVramManager)
    {
        u32 offset = objVramManager->Alloc(checkIconTilesLen);
        dma_ntrCopy32(3, checkIconTiles, objVramManager->GetVramAddress(offset), checkIconTilesLen);
        _buttons[0]->SetIconVramOffset(offset);
        offset = objVramManager->Alloc(closeIconTilesLen);
        dma_ntrCopy32(3, closeIconTiles, objVramManager->GetVramAddress(offset), closeIconTilesLen);
        _buttons[1]->SetIconVramOffset(offset);
    }
}

void QuitBottomSheetView::Update()
{
    BottomSheetView::Update();
    for (u32 i = 0; i < _labels.size(); i++)
        _labels[i]->SetPosition(sTexts[i].x, _position.y + sTexts[i].y);
    _buttons[0]->SetPosition(32, _position.y + 94);
    _buttons[1]->SetPosition(128, _position.y + 94);
}

void QuitBottomSheetView::Draw(GraphicsContext& graphicsContext)
{
    graphicsContext.SetClipArea(GetBounds());
    u32 oldPrio = graphicsContext.SetPriority(1);
    for (auto& label : _labels)
    {
        label->SetBackgroundColor(_materialColorScheme->GetColor(md::sys::color::surfaceContainerLow));
        label->SetForegroundColor(_materialColorScheme->onSurface);
    }
    BottomSheetView::Draw(graphicsContext);
    graphicsContext.SetPriority(oldPrio);
    graphicsContext.ResetClipArea();
}

bool QuitBottomSheetView::HandleInput(const InputProvider& inputProvider, FocusManager& focusManager)
{
    if (inputProvider.Triggered(InputKey::B))
    {
        Close();
        return true;
    }
    return false;
}

SharedPtr<View> QuitBottomSheetView::MoveFocus(const SharedPtr<View>& currentFocus,
    FocusMoveDirection direction, View* source)
{
    if (direction == FocusMoveDirection::Left)
        return _buttons[0];
    if (direction == FocusMoveDirection::Right)
        return _buttons[1];
    return nullptr;
}

void QuitBottomSheetView::SetGraphics(const IconButton2DView::VramToken& iconButtonVramToken)
{
    for (auto& button : _buttons)
        button->SetGraphics(iconButtonVramToken);
}

void QuitBottomSheetView::Close()
{
    _controller->HideDisplaySettings();
}
