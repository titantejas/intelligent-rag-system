import { useRef, useState } from "react";


function PDFUploader({
    onUpload,
    uploading,
}) {

    const fileInputRef = useRef(null);

    const [selectedFiles, setSelectedFiles] =
        useState([]);


    const handleFileChange = (event) => {

        const files = Array.from(
            event.target.files
        );

        setSelectedFiles(files);
    };


    const handleChooseFiles = () => {

        fileInputRef.current?.click();
    };


    const handleUpload = async () => {

        if (!selectedFiles.length) {
            return;
        }

        await onUpload(
            selectedFiles
        );

        setSelectedFiles([]);

        if (fileInputRef.current) {
            fileInputRef.current.value = "";
        }
    };


    return (
        <section className="upload-section">

            <div className="section-title">

                <div>
                    <h2>
                        Upload PDFs
                    </h2>

                    <p>
                        Upload one or more PDF documents
                        to analyze them with AI.
                    </p>
                </div>

            </div>


            <div className="upload-box">

                <div className="upload-icon">
                    ↑
                </div>

                <h3>
                    Select PDF files
                </h3>

                <p>
                    You can upload multiple PDFs at once.
                </p>

                <input
                    ref={fileInputRef}
                    type="file"
                    accept=".pdf,application/pdf"
                    multiple
                    hidden
                    onChange={handleFileChange}
                />

                <button
                    type="button"
                    className="secondary-button"
                    onClick={handleChooseFiles}
                >
                    Choose Files
                </button>


                {selectedFiles.length > 0 && (

                    <div className="selected-files">

                        <p>
                            {selectedFiles.length} file
                            {selectedFiles.length !== 1
                                ? "s"
                                : ""} selected
                        </p>

                        {selectedFiles.map(
                            (file, index) => (

                                <div
                                    key={`${file.name}-${index}`}
                                    className="selected-file"
                                >
                                    <span>
                                        {file.name}
                                    </span>

                                    <span>
                                        {(
                                            file.size /
                                            1024 /
                                            1024
                                        ).toFixed(2)} MB
                                    </span>
                                </div>

                            )
                        )}

                    </div>

                )}


                <button
                    type="button"
                    className="primary-button"
                    disabled={
                        uploading ||
                        selectedFiles.length === 0
                    }
                    onClick={handleUpload}
                >

                    {uploading
                        ? "Processing..."
                        : "Upload PDFs"}

                </button>

            </div>

        </section>
    );
}

export default PDFUploader;