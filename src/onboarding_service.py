from .database import connect
import logging

logger = logging.getLogger(__name__)

def profile(employee_id, path=None):
    try:
        if not employee_id or not isinstance(employee_id, str):
            logger.warning(f"Invalid employee_id: {employee_id}")
            return None
        
        with connect(path) if path else connect() as conn:
            row = conn.execute("SELECT * FROM employees WHERE employee_id=?", (employee_id,)).fetchone()
            return dict(row) if row else None
    except Exception as e:
        logger.error(f"Error retrieving profile for {employee_id}: {e}")
        return None

def tasks(employee_id, path=None):
    try:
        if not employee_id or not isinstance(employee_id, str):
            logger.warning(f"Invalid employee_id: {employee_id}")
            return []
        
        with connect(path) if path else connect() as conn:
            return [dict(r) for r in conn.execute("SELECT task, completed FROM tasks WHERE employee_id=? ORDER BY rowid", (employee_id,))]
    except Exception as e:
        logger.error(f"Error retrieving tasks for {employee_id}: {e}")
        return []

def set_status(employee_id, task, completed, path=None):
    try:
        if not employee_id or not task or not isinstance(employee_id, str) or not isinstance(task, str):
            logger.warning(f"Invalid parameters: employee_id={employee_id}, task={task}")
            return False
        
        with connect(path) if path else connect() as conn:
            result = conn.execute(
                "UPDATE tasks SET completed=? WHERE employee_id=? AND task=?",
                (int(completed), employee_id, task)
            )
            success = result.rowcount == 1
            if not success:
                logger.warning(f"Task not found: {task} for employee {employee_id}")
            return success
    except Exception as e:
        logger.error(f"Error updating task status: {e}")
        return False

def get_available_tasks_for_role(role):
    try:
        from .database import TASKS
        return TASKS.get(role, [])
    except Exception as e:
        logger.error(f"Error retrieving tasks for role {role}: {e}")
        return []
