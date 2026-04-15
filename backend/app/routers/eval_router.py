from fastapi import APIRouter

from app.research.eval.runner import BenchmarkRunner

router = APIRouter(prefix="/eval", tags=["eval"])


@router.get("/benchmarks")
async def list_benchmarks():
    runner = BenchmarkRunner("benchmarks/starter")
    return [case.model_dump(mode="json") for case in runner.load_cases()]


@router.post("/benchmarks/run")
async def run_benchmarks():
    runner = BenchmarkRunner("benchmarks/starter")
    report = await runner.write_report("benchmarks/starter/report.json")
    return report.model_dump(mode="json")
