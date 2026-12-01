from app.core.tps_read import tps_read_connection


def test_tps_read_connection_can_execute_select(app):
    with app.app_context(), tps_read_connection() as connection:
        assert connection.exec_driver_sql("SELECT 1").scalar_one() == 1
