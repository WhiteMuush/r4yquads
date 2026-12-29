#include "common.h"
#include <string.h>
#include <algorithm>
#include <libtwl/mem/memVram.h>
#include "gui/Gx.h"
#include "gui/GraphicsContext.h"
#include "gui/materialDesign.h"
#include "gui/input/InputProvider.h"
#include "romBrowser/FileType/FileCover.h"
#include "CoverView.h"
#include "CoverFlowRecyclerView.h"

// Screen geometry, in pixels. The cover is drawn flat in the middle of the screen.
#define COVER_CENTER_Y      103
#define TITLE_X             56      // between the two corner decorations
#define TITLE_Y             35      // just above the cover
#define TITLE_WIDTH         144
#define COVER_SLIDE         256     // distance between two covers while sliding
#define ARROW_MARGIN        26      // arrow tip, from the screen edge
#define ARROW_WIDTH         11
#define ARROW_HALF_HEIGHT   13
#define ARROW_THICKNESS     5
#define ARROW_TOUCH_WIDTH   75      // the whole side of the screen, up to the cover
// A stylus can lose contact for a moment: a new arrow press this soon is the same one.
#define ARROW_GUARD_FRAMES  6
#define ARROW_TOUCH_TOP     44      // below the app bar buttons

// Scene units per pixel are 1 horizontally and 4/3 vertically.
static fix16<12> arrowX(int screenX)
{
    return fix16<12>::FromRawValue(screenX << 6);
}

static fix16<12> arrowY(int screenY)
{
    return fix16<12>::FromRawValue((screenY << 8) / 3);
}

// One chevron stroke pair; direction is -1 for the left arrow and 1 for the right one.
static void drawArrow(int tipX, int direction)
{
    int backX = tipX - direction * ARROW_WIDTH;
    int inner = tipX - direction * ARROW_THICKNESS;
    int innerBack = backX - direction * ARROW_THICKNESS;
    for (int side = -1; side <= 1; side += 2)
    {
        Gx::Begin(GX_PRIMITIVE_QUAD);
        {
            Gx::Color(31, 24, 5);
            Gx::Vtx16(arrowX(tipX), arrowY(COVER_CENTER_Y), 0);
            Gx::VtxXY(arrowX(inner), arrowY(COVER_CENTER_Y));
            Gx::VtxXY(arrowX(innerBack), arrowY(COVER_CENTER_Y + side * ARROW_HALF_HEIGHT));
            Gx::VtxXY(arrowX(backX), arrowY(COVER_CENTER_Y + side * ARROW_HALF_HEIGHT));
        }
        Gx::End();
    }
}

void CoverFlowRecyclerView::SetTitleFont(const nft2_header_t* font)
{
    _title = Label2DView::CreateShared(TITLE_WIDTH, 16, 128, font);
    _title->SetHorizontalAlignment(Alignment::Center);
    _title->SetEllipsisStyle(LabelView::EllipsisStyle::Marquee);
    _title->SetPosition(TITLE_X, TITLE_Y);
}

void CoverFlowRecyclerView::InitVram(const VramContext& vramContext)
{
    CoverFlowRecyclerViewBase::InitVram(vramContext);
    if (_title)
        _title->InitVram(vramContext);
}

void CoverFlowRecyclerView::VBlank()
{
    CoverFlowRecyclerViewBase::VBlank();
    if (_title)
        _title->VBlank();
}

// Without a cover image every game looks the same, so its file name is shown.
void CoverFlowRecyclerView::UpdateTitle()
{
    if (!_title)
        return;

    const char* name = _selectedItem
        ? static_cast<CoverView*>(_selectedItem->view.GetPointer())->GetFallbackName()
        : nullptr;
    if (name != _titleName)
    {
        _titleName = name;
        char text[256];
        strncpy(text, name ? name : "", sizeof(text) - 1);
        text[sizeof(text) - 1] = 0;
        char* extension = strrchr(text, '.');
        if (extension && extension != text)
            *extension = 0;
        _title->SetText(text);
    }
    _title->Update();
}

void CoverFlowRecyclerView::Update()
{
    if (_itemCount == 0)
    {
        return;
    }

    _scrollAnimator.Update();
    if (_arrowGuardFrames > 0)
        _arrowGuardFrames--;

    int rangeStartIndex = _scrollAnimator.GetValue().Int() - 2;
    int rangeEndIndex = _scrollAnimator.GetValue().Int() + 1 + 2;
    rangeStartIndex = std::clamp(rangeStartIndex, 0, (int)_itemCount - 1);
    rangeEndIndex = std::clamp(rangeEndIndex, 0, (int)_itemCount);

    if (_curRangeStart != rangeStartIndex || _curRangeLength != rangeEndIndex - rangeStartIndex)
    {
        LOG_DEBUG("range: %d - %d\n", rangeStartIndex, rangeEndIndex - 1);
        if (_curRangeLength != 0)
        {
            if (_curRangeStart < rangeStartIndex)
                ReleaseRange(_curRangeStart, rangeStartIndex);

            if (rangeEndIndex < _curRangeStart + _curRangeLength)
                ReleaseRange(rangeEndIndex, _curRangeStart + _curRangeLength);
        }

        BindRange(rangeStartIndex, rangeEndIndex);

        _curRangeStart = rangeStartIndex;
        _curRangeLength = rangeEndIndex - rangeStartIndex;
    }

    for (u32 i = _viewPoolFreeCount; i < _viewPool.size(); i++)
    {
        UpdateItemPosition(i);
        _viewPool[i].view->SetPosition(_viewPoolEx[i].xPosition.Int(), 32 + 72);
        _viewPool[i].view->Update();
    }

    UpdateTitle();
}

void CoverFlowRecyclerView::Draw(GraphicsContext& graphicsContext)
{
    if (_title && _titleName)
    {
        _title->SetBackgroundColor(Rgb<8, 8, 8>(20, 18, 20));
        _title->SetForegroundColor(Rgb<8, 8, 8>(240, 236, 232));
        _title->Draw(graphicsContext);
    }

    Gx::PolygonAttr(GX_LIGHTMASK_0, GX_POLYGON_MODE_MODULATE, GX_DISPLAY_MODE_FRONT,
        false, false, false, GX_DEPTH_FUNC_LESS, false, 31, 0);

    Gx::MtxMode(GX_MTX_MODE_PROJECTION);
    Gx::MtxPush();
    fix32<12> near = 2;
    fix32<12> far = 100;
    fix32<12> left = -1;
    fix32<12> right = 1;
    fix32<12> top = -1;
    fix32<12> bottom = 1;
    mtx44_t perspectiveMtx =
    {
        ((2 * near) / (right - left)).GetRawValue(), 0, 0, 0,
        0, ((2 * near) / (top - bottom)).GetRawValue(), 0, 0,
        ((right + left) / (right - left)).GetRawValue(), ((top + bottom) / (top - bottom)).GetRawValue(), ((far + near) / (near - far)).GetRawValue(), -FX32_ONE * 64,
        0, 0, ((2 * far * near) / (near - far)).GetRawValue(), 0
    };
    Gx::MtxLoad44(&perspectiveMtx);
    Gx::MtxMode(GX_MTX_MODE_POSITION_VECTOR);
    Gx::MtxIdentity();
    Gx::LightVector(0, 0, 0, -0x200);
    Gx::LightColor(0, 0x7FFF);
    Gx::DiffuseAmbient(Rgb<5, 5, 5>(16, 16, 16), false, Rgb<5, 5, 5>(20, 20, 20));
    Gx::SpecularEmission(0, false, 0);
    // Gx::MtxScale(2.0 / (128.0 / 64.0), 2.0 / (96.0 / 64.0), 1);
    Gx::MtxTranslate(-128, /*-96*/-128, fix32<12>(-4));

    for (u32 i = _viewPoolFreeCount; i < _viewPool.size(); i++)
    {
        // Only the centered cover, plus the one sliding in during a move.
        if ((_viewPool[i].itemIdx - _scrollAnimator.GetValue()).Abs() >= 1)
            continue;

        graphicsContext.SetPolygonId(i);
        Gx::MtxPush();
        {
            fix32<12> x = _viewPoolEx[i].xPosition;
            mtx43_t mtx =
            {
                fix32<18>(1).GetRawValue(), 0, 0,
                0, FX32_ONE * 64, 0,
                0, 0, FX32_ONE,
                x.GetRawValue() + 2048, 137 * FX32_ONE + 2048, 0
            };
            Gx::MtxMult43(&mtx);
            Gx::MtxScale(1.0 / 8, /*1.0 / 8*/1.0/*/6*/, 1);
            _viewPool[i].view->Draw(graphicsContext);
        }
        Gx::MtxPop(1);
    }

    // Arrows: untextured, unlit, only shown when there is something on that side.
    Gx::TexImageParam(0u);
    Gx::PolygonAttr(GX_LIGHTMASK_NONE, GX_POLYGON_MODE_MODULATE, GX_DISPLAY_MODE_BOTH,
        false, false, false, GX_DEPTH_FUNC_LESS, false, 31, 0);
    Gx::MtxPush();
    Gx::MtxScale(64, 64, 1);
    if (GetSelectedItem() > 0)
        drawArrow(ARROW_MARGIN, -1);
    if (GetSelectedItem() >= 0 && GetSelectedItem() < (int)_itemCount - 1)
        drawArrow(256 - ARROW_MARGIN, 1);
    Gx::MtxPop(1);

    Gx::MtxMode(GX_MTX_MODE_PROJECTION);
    Gx::MtxPop(1);
    Gx::MtxMode(GX_MTX_MODE_POSITION_VECTOR);
}

bool CoverFlowRecyclerView::HandleInput(const InputProvider& inputProvider, FocusManager& focusManager)
{
    if (_itemCount != 0 && inputProvider.Triggered(InputKey::L | InputKey::R))
    {
        int direction = inputProvider.Triggered(InputKey::L) ? -1 : 1;
        int selected = std::clamp(_selectedItem->itemIdx + 10 * direction, 0, (int)_itemCount - 1);

        focusManager.Unfocus();
        SetSelectedItem(selected, false);
        focusManager.Focus(_selectedItem->view);
        return true;
    }

    return View::HandleInput(inputProvider, focusManager);
}

void CoverFlowRecyclerView::HandlePenDown(const Point& touchPoint, FocusManager& focusManager)
{
    if (GetBounds().Contains(touchPoint) || GetArrowAt(touchPoint) != 0)
    {
        _penDown = true;
        _penDownPosition = touchPoint;
        _hasScrollStarted = false;
        _penDownScrollOffset = _scrollAnimator.GetValue();
        _penDownArrow = GetArrowAt(touchPoint);

        if (_itemCount > 0)
        {
            if (_penDownArrow == 0)
            {
                _selectedItem->view->HandlePenDown(touchPoint, focusManager);
            }
            else if (_arrowGuardFrames == 0)
            {
                // react on contact: a finger that slips or lifts off elsewhere still counts
                focusManager.Unfocus();
                SetSelectedItem(std::clamp(_selectedItem->itemIdx + _penDownArrow, 0, (int)_itemCount - 1), false);
                focusManager.Focus(_selectedItem->view);
            }
        }
    }
}

void CoverFlowRecyclerView::HandlePenMove(const Point& touchPoint, FocusManager& focusManager)
{
    if (!_penDown || _penDownArrow != 0)
    {
        return;
    }

    if (!_hasScrollStarted)
    {
        if (_itemCount > 0)
        {
            _selectedItem->view->HandlePenMove(touchPoint, focusManager);
        }

        int dx = touchPoint.x - _penDownPosition.x;
        int dy = touchPoint.y - _penDownPosition.y;
        if (dx * dx + dy * dy > 7 * 7)
        {
            bool shouldScrollStart = std::abs(touchPoint.x - _penDownPosition.x) > std::abs(touchPoint.y - _penDownPosition.y);
            if (shouldScrollStart)
            {
                _hasScrollStarted = true;
            }
            else
            {
                _penDown = false; //wrong direction drag, so cancel it
            }

            if (_itemCount > 0)
            {
                _selectedItem->view->HandlePenUp(Point(-1, -1), focusManager);
            }
        }
    }
    else
    {
        fix32<12> newScrollOffset = _penDownScrollOffset + fix32<12>(_penDownPosition.x - touchPoint.x) * (1.0 / COVER_WIDTH);
        if (newScrollOffset < 0)
        {
            newScrollOffset = 0;
            _penDownScrollOffset = 0;
            _penDownPosition.x = touchPoint.x;
        }
        else if (newScrollOffset > (int)_itemCount - 1)
        {
            newScrollOffset = (int)_itemCount - 1;
            _penDownScrollOffset = newScrollOffset;
            _penDownPosition.x = touchPoint.x;
        }

        _scrollAnimator = Animator<fix32<12>>(newScrollOffset);
    }
}

int CoverFlowRecyclerView::GetArrowAt(const Point& point) const
{
    if (point.y < ARROW_TOUCH_TOP)
        return 0;
    if (point.x < ARROW_TOUCH_WIDTH)
        return -1;
    if (point.x >= 256 - ARROW_TOUCH_WIDTH)
        return 1;
    return 0;
}

void CoverFlowRecyclerView::HandlePenUp(const Point& lastTouchPoint, FocusManager& focusManager)
{
    if (_penDownArrow != 0)
    {
        _penDown = false; // already handled on contact
        _arrowGuardFrames = ARROW_GUARD_FRAMES;
        return;
    }

    if (_hasScrollStarted)
    {
        SetSelectedItem((_scrollAnimator.GetValue() + 0.5).Int(), false);
    }

    if (_itemCount > 0)
    {
        _selectedItem->view->HandlePenUp(lastTouchPoint, focusManager);
        focusManager.Focus(_selectedItem->view);
    }

    _penDown = false;
}

void CoverFlowRecyclerView::SetSelectedItem(int itemIdx, bool initial)
{
    CoverFlowRecyclerViewBase::SetSelectedItem(itemIdx, initial);

    if (itemIdx < 0 || itemIdx >= (int)_itemCount)
    {
        return;
    }

    if (initial)
    {
        _scrollAnimator = Animator<fix32<12>>(itemIdx);
    }
    else
    {
        _scrollAnimator.Goto(itemIdx, md::sys::motion::duration::medium4, &md::sys::motion::easing::standard);
    }
}

void CoverFlowRecyclerView::UpdateItemPosition(int viewPoolIndex)
{
    fix32<12> offset = _viewPool[viewPoolIndex].itemIdx - _scrollAnimator.GetValue();
    _viewPoolEx[viewPoolIndex].xPosition = offset.Clamp(-1, 1) * COVER_SLIDE + 256 / 2;
}
