import { useEffect, useState } from "react";

import Header from "./components/Header";
import PDFUploader from "./components/PDFUploader";
import FileList from "./components/FileList";
import QueryBox from "./components/QueryBox";
import AnswerBox from "./components/AnswerBox";
import Loading from "./components/Loading";

import {
    getDocuments,
    uploadPDFs,
    deleteDocument,
    queryDocuments,
} from "./services/api";

import "./App.css";


function App() {

    const [documents, setDocuments] =
        useState([]);

    const [loadingDocuments, setLoadingDocuments] =
        useState(true);

    const [uploading, setUploading] =
        useState(false);

    const [querying, setQuerying] =
        useState(false);

    const [deletingId, setDeletingId] =
        useState(null);

    const [result, setResult] =
        useState(null);

    const [error, setError] =
        useState("");


    /*
    |--------------------------------------------------------------------------
    | Load documents
    |--------------------------------------------------------------------------
    */

    const loadDocuments = async () => {

        try {

            setLoadingDocuments(true);

            const data =
                await getDocuments();

            setDocuments(
                data.documents || []
            );

        } catch (err) {

            setError(
                err.response?.data?.detail ||
                "Unable to load documents."
            );

        } finally {

            setLoadingDocuments(false);
        }
    };


    /*
    |--------------------------------------------------------------------------
    | Initial load
    |--------------------------------------------------------------------------
    */

    useEffect(() => {

        loadDocuments();

    }, []);


    /*
    |--------------------------------------------------------------------------
    | Upload PDFs
    |--------------------------------------------------------------------------
    */

    const handleUpload = async (
        files
    ) => {

        try {

            setError("");

            setUploading(true);

            await uploadPDFs(files);

            await loadDocuments();

        } catch (err) {

            setError(
                err.response?.data?.detail ||
                "PDF upload failed."
            );

        } finally {

            setUploading(false);
        }
    };


    /*
    |--------------------------------------------------------------------------
    | Delete document
    |--------------------------------------------------------------------------
    */

    const handleDelete = async (
        documentId
    ) => {

        const confirmed =
            window.confirm(
                "Are you sure you want to delete this document?"
            );

        if (!confirmed) {
            return;
        }


        try {

            setError("");

            setDeletingId(
                documentId
            );

            await deleteDocument(
                documentId
            );

            await loadDocuments();

            /*
             * Clear answer if the deleted document
             * was being used by the current result.
             */

            setResult(null);

        } catch (err) {

            setError(
                err.response?.data?.detail ||
                "Unable to delete document."
            );

        } finally {

            setDeletingId(null);
        }
    };


    /*
    |--------------------------------------------------------------------------
    | Query documents
    |--------------------------------------------------------------------------
    */

    const handleQuery = async ({
        question,
        document_id,
    }) => {

        try {

            setError("");

            setQuerying(true);

            const data =
                await queryDocuments({
                    question,
                    document_id,
                    top_k: 5,
                    similarity_threshold: 0.5,
                });

            setResult(data);

        } catch (err) {

            setResult(null);

            setError(
                err.response?.data?.detail ||
                "Unable to process your question."
            );

        } finally {

            setQuerying(false);
        }
    };


    return (
        <div className="app">

            <Header />


            <main className="main-container">

                {/* -----------------------------------------
                    Error
                ----------------------------------------- */}

                {error && (

                    <div className="error-message">

                        <strong>
                            Error:
                        </strong>

                        <span>
                            {error}
                        </span>

                        <button
                            type="button"
                            onClick={() =>
                                setError("")
                            }
                        >
                            ×
                        </button>

                    </div>

                )}


                {/* -----------------------------------------
                    Upload
                ----------------------------------------- */}

                <PDFUploader
                    onUpload={
                        handleUpload
                    }
                    uploading={
                        uploading
                    }
                />


                {/* -----------------------------------------
                    Documents
                ----------------------------------------- */}

                {loadingDocuments ? (

                    <Loading
                        text="Loading documents..."
                    />

                ) : (

                    <FileList
                        documents={
                            documents
                        }
                        onDelete={
                            handleDelete
                        }
                        deletingId={
                            deletingId
                        }
                    />

                )}


                {/* -----------------------------------------
                    Query
                ----------------------------------------- */}

                <QueryBox
                    documents={
                        documents
                    }
                    onQuery={
                        handleQuery
                    }
                    querying={
                        querying
                    }
                />


                {/* -----------------------------------------
                    Answer
                ----------------------------------------- */}

                <AnswerBox
                    result={
                        result
                    }
                    loading={
                        querying
                    }

                />

            </main>


            <footer className="app-footer">

                <p>
                    RAG System • Local AI PDF Analysis
                </p>

            </footer>

        </div>
    );
}

export default App;