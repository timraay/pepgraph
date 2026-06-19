from pepgraph.project import Project

if __name__ == "__main__":
    project = Project.get_by_name("swift")
    histogram = project.ged_histogram()
