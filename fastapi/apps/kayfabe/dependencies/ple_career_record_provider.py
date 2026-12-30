from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from core.matrix.grid_oracle_database_manager import get_db
from kayfabe.adapter.outbound.pg.ple_career_result_pg_repository import (
    PleCareerResultPgRepository,
)
from kayfabe.app.ports.input.ple_career_record_use_case import PleCareerRecordUseCase
from kayfabe.app.ports.output.ple_career_record_read_repository import (
    PleCareerRecordReadRepository,
)
from kayfabe.app.use_cases.ple_career_record_interactor import (
    PleCareerRecordInteractor,
)


def get_ple_career_record_repository(
    db: AsyncSession = Depends(get_db),
) -> PleCareerRecordReadRepository:
    return PleCareerResultPgRepository(db=db)


def get_ple_career_record_use_case(
    repository: PleCareerRecordReadRepository = Depends(
        get_ple_career_record_repository
    ),
) -> PleCareerRecordUseCase:
    return PleCareerRecordInteractor(repository=repository)
