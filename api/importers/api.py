from django.shortcuts import get_object_or_404
from ninja import Router
from ninja.errors import HttpError

from .models import ImportRun

router = Router()


def require_staff(request):
    if not request.user.is_authenticated or not request.user.is_admin:
        raise HttpError(403, "Admin access required")


@router.get("/runs")
def list_runs(request):
    require_staff(request)
    return [
        {
            "uuid": str(run.uuid),
            "source": run.source,
            "hymnal_code": run.hymnal_code,
            "status": run.status,
            "dry_run": run.dry_run,
            "overwrite": run.overwrite,
            "summary": run.summary,
            "created_at": run.created_at.isoformat(),
            "completed_at": run.completed_at.isoformat() if run.completed_at else None,
        }
        for run in ImportRun.objects.prefetch_related("issues").all()
    ]


@router.get("/runs/{run_id}")
def get_run(request, run_id: str):
    require_staff(request)
    run = get_object_or_404(ImportRun.objects.prefetch_related("issues"), uuid=run_id)
    return {
        "uuid": str(run.uuid),
        "source": run.source,
        "hymnal_code": run.hymnal_code,
        "status": run.status,
        "dry_run": run.dry_run,
        "overwrite": run.overwrite,
        "summary": run.summary,
        "created_at": run.created_at.isoformat(),
        "completed_at": run.completed_at.isoformat() if run.completed_at else None,
        "issues": [
            {
                "uuid": str(issue.uuid),
                "issue_type": issue.issue_type,
                "source_url": issue.source_url,
                "message": issue.message,
                "payload": issue.payload,
                "hymn_id": str(issue.hymn.uuid) if issue.hymn else None,
            }
            for issue in run.issues.all()
        ],
    }
