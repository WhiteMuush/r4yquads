#pragma once
#include <array>
#include "CoverFlowRecyclerViewBase.h"
#include "animation/Animator.h"
#include "gui/views/Label2DView.h"

class CoverFlowRecyclerView : public CoverFlowRecyclerViewBase
{
    SHARED_ONLY(CoverFlowRecyclerView)

public:
    void InitVram(const VramContext& vramContext) override;
    void VBlank() override;
    void SetTitleFont(const nft2_header_t* font);
    void Update() override;
    void Draw(GraphicsContext& graphicsContext) override;

    bool HandleInput(const InputProvider& inputProvider, FocusManager& focusManager) override;
    void HandlePenDown(const Point& touchPoint, FocusManager& focusManager) override;
    void HandlePenMove(const Point& touchPoint, FocusManager& focusManager) override;
    void HandlePenUp(const Point& lastTouchPoint, FocusManager& focusManager) override;

private:
    struct ViewPoolEntryEx
    {
        fix32<12> xPosition;
    };

    std::array<ViewPoolEntryEx, 10> _viewPoolEx;
    Animator<fix32<12>> _scrollAnimator = Animator<fix32<12>>(0);
    bool _penDown = false;
    Point _penDownPosition = Point(0, 0);
    bool _hasScrollStarted = false;
    fix32<12> _penDownScrollOffset = 0;
    int _penDownArrow = 0;
    int _arrowGuardFrames = 0;
    SharedPtr<Label2DView> _title;
    const char* _titleName = nullptr;

    void UpdateTitle();

    explicit CoverFlowRecyclerView() { }

    void SetSelectedItem(int itemIdx, bool initial) override;

    void UpdateItemPosition(int viewPoolIndex);
    int GetArrowAt(const Point& point) const;

    void SwapViewPoolEntry(int indexA, int indexB) override
    {
        CoverFlowRecyclerViewBase::SwapViewPoolEntry(indexA, indexB);
        std::swap(_viewPoolEx[indexA], _viewPoolEx[indexB]);
    }
};
