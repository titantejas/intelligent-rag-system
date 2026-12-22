function Header() {
    return (
        <header className="app-header">

            <div className="header-content">

                <div className="brand">

                    <div className="brand-icon">
                        R
                    </div>

                    <div>
                        <h1>
                            RAG System
                        </h1>

                        <p>
                            Intelligent PDF Analysis
                        </p>
                    </div>

                </div>

                <div className="status-badge">
                    <span className="status-dot"></span>
                    Local AI
                </div>

            </div>

        </header>
    );
}

export default Header;