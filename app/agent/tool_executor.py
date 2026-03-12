# from app.vector.vector_store import search_document


# def execute_action(action, params, db=None):

#     if action == "knowledge_search":

#         docs = search_document(params["query"])

#         return {
#             "source": "vector_db",
#             "data": docs
#         }

#     if action == "database_query":

#         return {
#             "source": "mysql",
#             "data": "Query database belum diimplementasikan"
#         }

#     if action == "llm_only":

#         return {
#             "source": "llm",
#             "data": params["query"]
#         }