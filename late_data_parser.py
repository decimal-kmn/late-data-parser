import struct
from datetime import datetime as dt

list_of_tags = []
tagkey_or_tagname = ''

try:
    file = open('example_bin_file/latedata.bin', 'rb')
except IOError:
    print('Error opening file')
else:
    with file:
        fileHeader = file.read(8)
        if len(fileHeader) < 8:
            print("Invalid file header")
            exit(1)

        totalBytes = int.from_bytes(fileHeader[:4], byteorder='little')
        fileType = int.from_bytes(fileHeader[4:6], byteorder='little')
        totalTags = int.from_bytes(fileHeader[6:8], byteorder='little')

        print(f"totalBytes: {totalBytes}, fileType: {fileType}, totalTags: {totalTags}")

        for _ in range(totalTags):
            wwTagKey = None
            tagName = None
            tagType = None
            totalValues = None
            position = 0

            if fileType == 62965:
                tagkey_or_tagname = 'wwTagKey'
                tagHeader = file.read(13)
                if len(tagHeader) < 13:
                    print("Incomplete tag header")
                    break

                wwTagKey = int.from_bytes(tagHeader[:2], byteorder='little')
                tagType = tagHeader[4]
                bytesForValue = tagHeader[6]
                totalValues = tagHeader[8]

                print(f"wwTagKey: {wwTagKey}, tagType: {tagType}, totalValues: {totalValues}")
                list_of_tags.append(str(wwTagKey))

            elif fileType == 63222:
                tagkey_or_tagname = 'TagName'
                stringLength_bytes = file.read(2)
                if len(stringLength_bytes) < 2:
                    print("Incomplete string length")
                    break
                stringLength = int.from_bytes(stringLength_bytes, byteorder='little')

                tagName_bytes = file.read(stringLength)
                if len(tagName_bytes) < stringLength:
                    print("Incomplete tagName")
                    break
                tagName = tagName_bytes.decode('ascii', errors='ignore').rstrip('\x00')

                tagInfo = file.read(9)
                if len(tagInfo) < 9:
                    print("Incomplete tag info")
                    break

                tagType = tagInfo[0]
                totalValues = tagInfo[4]

                print(f"TagName: {tagName}, tagType: {tagType}, totalValues: {totalValues}")
                list_of_tags.append(tagName)
            else:
                print(f"Unknown fileType: {fileType}")
                break

            # determine the size of the value entry (position) depending on the TagType
            if tagType == 1:   # Float
                position = 16
            elif tagType == 2: # Digital
                position = 13
            elif tagType == 3: # String
                position = 37
            else:
                print(f"Unsupported tagType: {tagType}")
                # skip values
                file.seek(totalValues * 16, 1)  # assume 16 bytes by default
                continue

            # read the values
            for _ in range(totalValues):
                VTQ = file.read(position)
                if len(VTQ) < position:
                    print("Incomplete VTQ record")
                    break

                timestamp_raw = int.from_bytes(VTQ[:8], byteorder='little')
                # Converting FILETIME (100-nanosecond intervals from 1601)
                try:
                    timestamp = dt.utcfromtimestamp((timestamp_raw - 116444736000000000) / 10000000) # utcfromtimestamp - is deprecated, but still...)
                    timestamp_str = timestamp.strftime('%Y-%m-%d %H:%M:%S')
                except (OverflowError, OSError):
                    timestamp_str = "INVALID_TIMESTAMP"

                quality1 = int.from_bytes(VTQ[8:10], byteorder='little')
                quality2 = int.from_bytes(VTQ[10:12], byteorder='little')

                value_data = VTQ[12:position]
                value = 'NULL'


                if value_data not in (b'\xff\xff\xff\xfe', b'\xfe', b'\x00' * len(value_data)):
                    try:
                        if tagType == 1:  # analog
                            value = struct.unpack('f', value_data[:4])[0]
                            value = f"{value:.3f}"
                        elif tagType == 2:  # bool (discrete)
                            value = int.from_bytes(value_data[:4], byteorder='little')
                        elif tagType == 3:  # String
                            clean_bytes = value_data.rstrip(b'\x00')  # убираем завершающие нули
                            try:
                                string_val = clean_bytes.decode('utf-8', errors='replace').strip()
                                value = string_val
                            except:
                                value = clean_bytes.hex()#show hex
                        else:
                            value = 'UNKNOWN_TYPE'
                    except struct.error:
                        value = 'UNPACK_ERROR'

                print(f">>> time: {timestamp_str}, quality: {quality2}, Value: {value}")
