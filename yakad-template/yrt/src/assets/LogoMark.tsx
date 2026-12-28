type LogoMarkProps = {
    size?: number;
    title?: string;
};

export default function LogoMark({ size = 40, title }: LogoMarkProps) {
    return (
        <svg
            xmlns="http://www.w3.org/2000/svg"
            viewBox="0 0 164 164"
            width={size}
            height={size}
            className="yakad-logo"
            role={title ? "img" : "presentation"}
            aria-hidden={title ? undefined : true}
            aria-label={title}
        >
            <path
                d="M 25 6 L 46 6 L 48 7 L 51 10 L 51 122 L 52 124 L 56 127 L 93 127 L 97 124 L 97 122 L 98 121 L 97 119 L 63 85 L 62 83 L 62 80 L 63 78 L 121 20 L 123 19 L 127 19 L 143 35 L 143 40 L 142 42 L 105 79 L 105 84 L 142 121 L 143 123 L 143 128 L 115 156 L 113 156 L 112 157 L 25 157 L 21 155 L 20 153 L 20 10 L 22 7 L 24 7 Z"
                fill="#2865F3"
            />
        </svg>
    );
}
