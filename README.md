# QR Code Generator App

This is a simple, user–friendly QR code generator built with [Streamlit](https://streamlit.io/).  It allows you to
quickly generate custom QR codes by entering any text or URL, selecting your preferred colours and image size, and
instantly viewing and downloading the result.  The QR codes are generated via the QuickChart API, which means
there’s no heavy image processing on your machine – everything stays fast and responsive.

## Features

- **Text/URL input:** Provide any text or link you wish to encode.
- **Colour selection:** Choose the colour of the QR code and its background using intuitive colour pickers.
- **Size control:** Specify the size of the generated image (100 px up to 800 px).
- **Instant preview:** See your QR code immediately after generation.
- **Download option:** Save the generated QR code as a PNG file with a single click.
- **Friendly UI:** Clean layout that works on both desktop and mobile devices.
- **Author credit:** Includes a footer noting that it was built with ❤️ by Syed Zaid Naqvi.

## Installation

To run this application locally, you need Python 3.8+ and pip.  After cloning or downloading the project, install
the dependencies:

```bash
pip install -r requirements.txt
```

## Usage

Start the Streamlit server by running the app script:

```bash
streamlit run app.py
```

The app will launch in your default browser at `http://localhost:8501`.  Enter a URL or any text, pick your
colours, choose a size, click **Generate QR Code**, and then download your custom QR.

## How It Works

The application uses the [QuickChart QR API](https://quickchart.io/documentation/qr-codes/) behind the scenes.  When
you click the generate button, the app sends a GET request to QuickChart with your encoded text and colour
parameters.  QuickChart returns a PNG image of the QR code, which is displayed in the app and offered as a
download.  You can customise the appearance of your QR codes without needing to manage QR code generation logic
yourself.

## Customisation

If you wish to change the appearance of the UI further, you can adjust the CSS injected via `st.markdown` at the
top of `app.py`.  Streamlit also supports [theme configuration](https://docs.streamlit.io/library/advanced-features/configuration) via a
`~/.streamlit/config.toml` file or by setting `theme` options in `st.set_page_config()`.

## License

This project is provided as‑is without any warranty.  Feel free to modify and use it for personal or commercial
projects.  Attribution to the original author is appreciated but not required.