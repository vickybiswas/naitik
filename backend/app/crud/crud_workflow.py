from app.crud.base import CRUDBase
from app.models.workflow import Workflow
from app.schemas.workflow import WorkflowCreate

class CRUDWorkflow(CRUDBase[Workflow, WorkflowCreate, WorkflowCreate]):
    pass

workflow = CRUDWorkflow(Workflow)
