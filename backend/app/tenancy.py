from contextvars import ContextVar
from sqlalchemy import event
from sqlalchemy.orm import with_loader_criteria

current_owner_id = ContextVar("current_owner_id", default=None)


def set_owner(owner_id):
    return current_owner_id.set(owner_id)


def reset_owner(token):
    current_owner_id.reset(token)


def install_tenant_events(Session):
    @event.listens_for(Session, "do_orm_execute")
    def _tenant_filter(execute_state):
        owner_id = current_owner_id.get()
        if owner_id is None or not execute_state.is_select:
            return
        from backend.app.models import Dataset, TestCase, EvaluationRun, EvaluationCaseResult, AgentExecution
        from backend.app.scheduled_models import ScheduledBenchmark
        for model in (Dataset, TestCase, EvaluationRun, EvaluationCaseResult, AgentExecution, ScheduledBenchmark):
            execute_state.statement = execute_state.statement.options(
                with_loader_criteria(model, lambda cls: cls.owner_id == owner_id, include_aliases=True)
            )

    @event.listens_for(Session, "before_flush")
    def _assign_owner(session, flush_context, instances):
        owner_id = current_owner_id.get()
        if owner_id is None:
            return
        from backend.app.models import Dataset, TestCase, EvaluationRun, EvaluationCaseResult, AgentExecution
        from backend.app.scheduled_models import ScheduledBenchmark
        owned = (Dataset, TestCase, EvaluationRun, EvaluationCaseResult, AgentExecution, ScheduledBenchmark)
        for obj in session.new:
            if isinstance(obj, owned):
                if obj.owner_id is None:
                    obj.owner_id = owner_id
                elif obj.owner_id != owner_id:
                    raise PermissionError("Cannot create records for another workspace.")
