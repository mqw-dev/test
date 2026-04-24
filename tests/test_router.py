from app.router import resolve_mode
from app.schemas import TaskCreateRequest, WorkflowMode


def test_router_priority_front_back_over_model_bg() -> None:
    request = TaskCreateRequest(
        front_asset_url="https://example.com/front.png",
        back_asset_url="https://example.com/back.png",
        model_asset_url="https://example.com/model.png",
        background_asset_url="https://example.com/bg.png",
    )
    assert resolve_mode(request) == WorkflowMode.FRONT_BACK_SPLIT


def test_router_model_bg_single_step_when_no_front_back() -> None:
    request = TaskCreateRequest(
        model_asset_url="https://example.com/model.png",
        background_asset_url="https://example.com/bg.png",
    )
    assert resolve_mode(request) == WorkflowMode.MODEL_BG_SINGLE_STEP


def test_router_normal_single_for_boundary_inputs() -> None:
    front_only = TaskCreateRequest(front_asset_url="https://example.com/front.png")
    back_only = TaskCreateRequest(back_asset_url="https://example.com/back.png")
    assert resolve_mode(front_only) == WorkflowMode.NORMAL_SINGLE
    assert resolve_mode(back_only) == WorkflowMode.NORMAL_SINGLE


def test_forced_mode_bypasses_auto_routing() -> None:
    request = TaskCreateRequest(
        mode=WorkflowMode.NORMAL_SINGLE,
        front_asset_url="https://example.com/front.png",
        back_asset_url="https://example.com/back.png",
    )
    assert resolve_mode(request) == WorkflowMode.NORMAL_SINGLE

