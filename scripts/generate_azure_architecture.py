"""Generate AgroGuard Azure architecture PNG with official Azure icons (diagrams + Graphviz)."""

from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "architecture"
GRAPHVIZ_BIN = ROOT / ".tools" / "graphviz" / "Graphviz-12.2.1-win64" / "bin"

os.environ["PATH"] = str(GRAPHVIZ_BIN) + os.pathsep + os.environ.get("PATH", "")

from diagrams import Cluster, Diagram, Edge
from diagrams.azure.analytics import Databricks, DataFactories
from diagrams.azure.devops import ApplicationInsights
from diagrams.azure.identity import ActiveDirectory
from diagrams.azure.integration import LogicApps
from diagrams.azure.ml import CognitiveServices, MachineLearningServiceWorkspaces
from diagrams.azure.security import KeyVaults
from diagrams.azure.storage import DataLakeStorage, StorageAccounts
from diagrams.onprem.analytics import PowerBI
from diagrams.onprem.ci import GithubActions
from diagrams.onprem.client import Users
from diagrams.onprem.compute import Server
from diagrams.saas.chat import Teams


def main() -> Path:
    OUT.mkdir(parents=True, exist_ok=True)
    out_stem = OUT / "agroguard-azure-architecture"

    graph_attr = {
        "bgcolor": "white",
        "pad": "0.45",
        "splines": "ortho",
        "nodesep": "0.5",
        "ranksep": "0.7",
        "fontsize": "13",
        "fontname": "Segoe UI",
    }
    node_attr = {"fontsize": "10", "fontname": "Segoe UI"}
    edge_attr = {"fontsize": "9", "fontname": "Segoe UI", "color": "#605E5C"}

    with Diagram(
        "AgroGuard — Azure platform architecture",
        filename=str(out_stem),
        outformat="png",
        show=False,
        direction="LR",
        graph_attr=graph_attr,
        node_attr=node_attr,
        edge_attr=edge_attr,
    ):
        with Cluster("External sources"):
            fao = Server("FAO FPMA API")
            wb = Server("World Bank API")
            analysts = Users("Market image\nuploads")

        with Cluster("Azure · rg-agroguard-prod"):
            with Cluster("Landing & secrets"):
                adls = DataLakeStorage("ADLS Gen2\nagrostorage/raw")
                kv = KeyVaults("Key Vault")

            with Cluster("Orchestration"):
                adf = DataFactories("Azure Data Factory\ndaily trigger")

            with Cluster("Azure Databricks lakehouse"):
                dbx = Databricks("Azure Databricks\nJobs · SQL · Unity Catalog")
                bronze = StorageAccounts("Bronze Delta")
                silver = StorageAccounts("Silver Delta")
                gold = StorageAccounts("Gold Delta\nsummary · indices\nalerts · forecasts")
                cog = CognitiveServices("Document Intelligence\nOCR")
                ml = MachineLearningServiceWorkspaces("Prophet + MLflow")

            with Cluster("Alerting"):
                logic = LogicApps("Logic Apps")
                teams = Teams("Microsoft Teams")

            entra = ActiveDirectory("Microsoft Entra ID")
            monitor = ApplicationInsights("Azure Monitor\n(optional)")

        with Cluster("Consumption"):
            pbi = PowerBI("Power BI\nsemantic model")
            web = Server("Command center\nweb /0.1–/0.6")

        with Cluster("CI"):
            gha = GithubActions("GitHub Actions\nwheel → DBFS")

        analysts >> adls
        adf >> Edge(label="orchestrates", style="dashed") >> dbx
        adls >> dbx
        dbx >> cog
        cog >> bronze >> silver >> gold
        fao >> gold
        wb >> gold
        gold >> ml
        gold >> pbi
        gold >> web
        gold >> Edge(label="alerts") >> logic >> teams
        kv >> Edge(style="dashed") >> cog
        kv >> Edge(style="dashed") >> logic
        entra >> Edge(style="dashed", label="identity") >> dbx
        gha >> Edge(style="dashed", label="whl") >> dbx
        dbx >> Edge(style="dashed") >> monitor

    return Path(str(out_stem) + ".png")


if __name__ == "__main__":
    path = main()
    print(path)
    print("bytes", path.stat().st_size if path.exists() else 0)
