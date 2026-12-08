"""User and service account auth for this AgentOS."""

from agno.os.authz import PLATFORM, READ, ROUTINES, RUN, Authorization, Role, ServiceAccount, UserDirectory

member = Role("member", scopes=[*READ, *RUN])
platform = Role("platform", scopes=[*READ, *RUN, *PLATFORM])
routines = Role("routines", scopes=[*ROUTINES])
routine_worker = ServiceAccount(name="routine-worker", role=routines)

# Every new user gets the "platform" role, giving them access to Super Agent, Goals, Tasks and Routines.
# In production systems, set default_role to "member" before onboarding external users
# and grant platform access as needed.
user_directory = UserDirectory(default_role=platform)
authorization = Authorization(roles=[member, platform, routines], service_accounts=[routine_worker])
