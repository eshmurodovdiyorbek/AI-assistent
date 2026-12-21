
import { useRef, useState, useEffect } from "react";
import "./CameraCapture.css";


function CameraCapture({ onCapture }) {

    const videoRef = useRef(null);
    const canvasRef = useRef(null);
    const streamRef = useRef(null);
    const previewUrlRef = useRef(null);

    const [isCameraOn, setIsCameraOn] = useState(false);
    const [capturedImage, setCapturedImage] = useState(null);
    const [error, setError] = useState("");


    // Kamerani yoqish
    const startCamera = async () => {

        try {

            setError("");

            if (!navigator.mediaDevices?.getUserMedia) {
                throw new Error(
                    "Brauzeringiz kamerani ishlatishni qo'llab-quvvatlamaydi. HTTPS yoki localhost kerak."
                );
            }

            const stream = await navigator.mediaDevices.getUserMedia({
                video: {
                    facingMode: "user"
                },
                audio: false
            });

            streamRef.current = stream;

            videoRef.current.srcObject = stream;

            await videoRef.current.play();

            setIsCameraOn(true);

        } catch (error) {

            if (error.name === "NotAllowedError") {
                setError(
                    "Kameradan foydalanishga ruxsat berilmadi."
                );
            } else if (error.name === "NotFoundError") {
                setError(
                    "Qurilmada kamera topilmadi."
                );
            } else {
                setError(
                    error.message || "Kamerani yoqishda xatolik yuz berdi."
                );
            }
        }
    };


    // Kamerani o'chirish
    const stopCamera = () => {

        if (streamRef.current) {

            streamRef.current.getTracks().forEach(track => {
                track.stop();
            });

            streamRef.current = null;
        }

        if (videoRef.current) {
            videoRef.current.srcObject = null;
        }

        setIsCameraOn(false);
    };


    // Rasmga olish
    const capturePhoto = () => {

        const video = videoRef.current;
        const canvas = canvasRef.current;

        if (!video || !canvas || !video.videoWidth) {
            setError("Kamera tasviri hali tayyor emas.");
            return;
        }

        canvas.width = video.videoWidth;
        canvas.height = video.videoHeight;

        const context = canvas.getContext("2d");

        context.drawImage(
            video,
            0,
            0,
            canvas.width,
            canvas.height
        );

        canvas.toBlob((blob) => {

            if (!blob) {
                setError("Rasmni yaratishda xatolik yuz berdi.");
                return;
            }

            const imageFile = new File(
                [blob],
                `camera-${Date.now()}.jpg`,
                {
                    type: "image/jpeg"
                }
            );

            if (previewUrlRef.current) {
                URL.revokeObjectURL(previewUrlRef.current);
            }

            const imageUrl = URL.createObjectURL(blob);

            previewUrlRef.current = imageUrl;

            setCapturedImage(imageUrl);

            setError("");

            if (onCapture) {
                onCapture(imageFile);
            }

        }, "image/jpeg", 0.9);
    };


    // Komponent yopilganda resurslarni tozalash
    useEffect(() => {

        return () => {

            if (streamRef.current) {
                streamRef.current.getTracks().forEach(track => {
                    track.stop();
                });
            }

            if (previewUrlRef.current) {
                URL.revokeObjectURL(previewUrlRef.current);
            }
        };

    }, []);


    return (
        <div className="camera-container">

            <div className="camera-header">
                <h3>Camera</h3>
            </div>

            {error && (
                <div className="camera-error">
                    {error}
                </div>
            )}

            <div className="camera-preview">

                <video
                    ref={videoRef}
                    autoPlay
                    playsInline
                    muted
                    className={isCameraOn ? "camera-video active" : "camera-video"}
                />

                {!isCameraOn && !capturedImage && (
                    <div className="camera-placeholder">
                        Kamera hozircha o'chirilgan
                    </div>
                )}

                <canvas
                    ref={canvasRef}
                    hidden
                />

            </div>

            <div className="camera-controls">

                {!isCameraOn ? (
                    <button onClick={startCamera}>
                        Kamerani yoqish
                    </button>
                ) : (
                    <>
                        <button onClick={capturePhoto}>
                            Rasmga olish
                        </button>

                        <button onClick={stopCamera}>
                            Kamerani o'chirish
                        </button>
                    </>
                )}

            </div>

            {capturedImage && (
                <div className="captured-image">

                    <h4>Olingan rasm</h4>

                    <img
                        src={capturedImage}
                        alt="Olingan rasm"
                    />

                </div>
            )}

        </div>
    );
}


export default CameraCapture;
