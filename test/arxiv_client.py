import arxiv

if __name__ == '__main__':
    # Construct the default API client.
    client = arxiv.Client()

    # Search for the 10 most recent articles matching the keyword "quantum."
    search = arxiv.Search(
        query="quantum AND submittedDate:[202601010610 TO 202601080610]",
        max_results=5,
        sort_by=arxiv.SortCriterion.SubmittedDate
    )

    results = client.results(search)

    # `results` is a generator; you can iterate over its elements one by one...
    for r in results:
        # print(r)
        print(f'title:{r.title}, authors:{r.authors}, entry_id:{r.entry_id}, pdf_url:{r.pdf_url}')
        # pdf_filename = f"{r.get_short_id()}.pdf"
        # r.download_pdf('./pdf', filename=pdf_filename)
