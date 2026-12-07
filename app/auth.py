"""User and service account auth for this AgentOS."""

from agno.os.authz import PLATFORM, READ, ROUTINES, RUN, Authorization, Role, ServiceAccount, UserDirectory

member = Role("member", scopes=[*READ, *RUN])
platform = Role("platform", scopes=[*READ, *RUN, *PLATFORM])
routines = Role("routines", scopes=[*ROUTINES])

routine_worker = ServiceAccount(name="routine-worker", role=routines)
user_directory = UserDirectory(default_role=member)
authorization = Authorization(roles=[member, platform, routines], service_accounts=[routine_worker])
