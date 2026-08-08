from fastapi.responses import JSONResponse


class ResponseHelper:
    @staticmethod
    def success(data=None, message: str = "Success", status_code: int = 200):
        return JSONResponse(
            status_code=status_code,
            content={"success": True, "message": message, "data": data},
        )

    @staticmethod
    def error(message: str = "Error", error=None, status_code: int = 400):
        return JSONResponse(
            status_code=status_code,
            content={
                "success": False,
                "message": message,
                "error": str(error) if error else None,
            },
        )
